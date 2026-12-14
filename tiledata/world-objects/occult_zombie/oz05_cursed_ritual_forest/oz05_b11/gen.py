#!/usr/bin/env python3
"""OZ05 Micro-Batch 11 generator (1-shot v5 + Derek Yu v3.1 mode).

Target sprite:
  - oz-w05-log-ravine-bridge (80x32 px = 5x2 tiles, formClass=B, decal=False)
    Weathered 3/4 fallen pine trunk bridge draped in damp moss with a small
    talisman stake at one end.
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/occult-zombie.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def paint_clay_lobe(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    tones: tuple[int, int, int, int],
    *,
    shade_se: bool = True,
) -> None:
    """Paint a chunky 3D clay lobe lit from 45-deg top-left with sel-out (open NW)."""
    t_sh, t_mid, t_lit, t_hi = tones
    x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
    y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))
    inside: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x + 0.5 - cx) / max(0.5, rx)
            dy = (y + 0.5 - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                inside.add((x, y))

    for (x, y) in inside:
        dx = (x + 0.5 - cx) / max(0.5, rx)
        dy = (y + 0.5 - cy) / max(0.5, ry)
        # 45-degree top-left directional illumination in contiguous zones (no 1px noise)
        illum = (-0.68 * dx) + (-0.73 * dy)
        if illum > 0.42:
            t = t_hi
        elif illum > 0.02:
            t = t_lit
        elif illum > -0.38:
            t = t_mid
        else:
            t = t_sh
        c.P(x, y, mat, t)

    if shade_se:
        for (x, y) in inside:
            dx = (x + 0.5 - cx) / max(0.5, rx)
            dy = (y + 0.5 - cy) / max(0.5, ry)
            # Selective outline ONLY on shaded south/east overhang edges, never sunlit NW
            is_se_edge = ((x + 1, y) not in inside or (x, y + 1) not in inside) and (dx + dy > 0.15)
            if is_se_edge:
                c.P(x, y, mat, max(0, t_sh - 1))


def paint_boulder(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    mat: str = "stone",
    *,
    top_h: int = 4,
) -> None:
    """Sculpt a faceted 3/4 ravine abutment rock with clear 35-45% top plane & sel-out."""
    # Rounded-polygon silhouette mask (avoids rectangular box look)
    pts: set[tuple[int, int]] = set()
    for dy in range(h):
        for dx in range(w):
            # Chamfer corners for chunky rock silhouette
            if dy == 0 and (dx < 2 or dx >= w - 2):
                continue
            if dy == 1 and (dx == 0 or dx == w - 1):
                continue
            if dy == h - 1 and (dx < 2 or dx >= w - 2):
                continue
            if dy == h - 2 and (dx == 0 or dx == w - 1):
                continue
            pts.add((x + dx, y + dy))

    split_x = x + int(w * 0.62)
    for (px, py) in pts:
        ly = py - y
        lx = px - x
        if ly < top_h:
            # 3/4 sunlit top plane
            t = 5 if lx < w * 0.55 else 4
            if ly == top_h - 1 and 1 <= lx <= w - 3:
                t = 6 if lx < w * 0.45 else 5  # 1px front bevel highlight
            c.P(px, py, mat, t)
        else:
            # Front-left mid facet vs front-right shaded facet
            if px < split_x:
                t = 3 if ly < top_h + 3 else 2
            else:
                t = 2 if ly < top_h + 2 else 1
            c.P(px, py, mat, t)

    # Selective dark rim ONLY along bottom & right contact edges
    for (px, py) in pts:
        if (px, py + 1) not in pts or ((px + 1, py) not in pts and py >= y + top_h):
            c.P(px, py, mat, 0)


def arch_y(x: int) -> int:
    """Subtle organic upward camber across the 80px fallen pine span."""
    norm = (x - 41.0) / 34.0
    camber = int(round(2.2 * max(0.0, 1.0 - norm * norm)))
    return 12 - camber


def build_log_ravine_bridge(ramps: PaletteRamps) -> MaterialCanvas:
    c = MaterialCanvas(80, 32, ramps)

    # ── 1. Grounded Ravine Bank Abutments (Left & Right) ──
    # Back earth mounds anchoring both ends of the fallen trunk
    paint_clay_lobe(c, 11.0, 22.5, 9.0, 5.5, "soil", (1, 2, 3, 4))
    paint_clay_lobe(c, 69.0, 22.5, 8.5, 5.5, "soil", (1, 2, 3, 4))

    # Left bank multi-stone abutment cluster (3 overlapping 3/4 rocks)
    paint_boulder(c, 2, 16, 11, 10, "flagstone", top_h=4)
    paint_boulder(c, 10, 20, 11, 8, "stone", top_h=3)
    paint_boulder(c, 4, 21, 8, 7, "stone", top_h=3)

    # Right bank multi-stone abutment cluster (3 overlapping 3/4 rocks)
    paint_boulder(c, 67, 15, 11, 11, "flagstone", top_h=4)
    paint_boulder(c, 60, 20, 11, 8, "stone", top_h=3)
    paint_boulder(c, 69, 21, 9, 7, "stone", top_h=3)

    # ── 2. Main Weathered 3/4 Fallen Pine Trunk (x=7..73) ──
    # 3/4 geometry:
    #   - 6px deep adze-worn walkable top plane (~40% of 15px trunk height)
    #   - 1px crisp sunlit front-top bevel ridge
    #   - 9px curved cylindrical dark pine bark front face with chunky bark plates
    top_depth = 6
    front_h = 9

    for x in range(7, 73):
        ty = arch_y(x)
        # Flared root buttress on left end (x=7..15)
        flare_top = 1 if x < 12 else 0
        flare_bot = 2 if x < 11 else (1 if x < 15 else 0)
        y_start = ty - flare_top
        y_bevel = ty + top_depth - 1
        y_bot = ty + top_depth + front_h - 1 + flare_bot

        # A) 3/4 Walkable Top Plane (weathered bleached cedar / heartwood planks)
        for y in range(y_start, y_bevel + 1):
            ly = y - y_start
            if ly == 0:
                # Far north bark rim (mid-dark wood, NOT pitch-black sel-out)
                c.P(x, y, "wood", 3 if (x // 6) % 2 == 0 else 2)
            elif y == y_bevel:
                # Sunlit 1px upper-front bevel catchlight between top & front planes
                seg = (x // 5) % 3
                c.P(x, y, "cedar", 6 if seg == 0 else 5)
            else:
                # Chunky 5-9px longitudinal heartwood grain bands (zero 1px noise)
                band = ((x + ly * 3) // 6) % 4
                if ly == 3 and 20 <= x <= 62 and ((x // 8) % 3 != 1):
                    # Deep longitudinal weathered check/fissure along log center
                    c.P(x, y, "floorwood", 2)
                elif band == 0:
                    c.P(x, y, "cedar", 5)
                elif band in (1, 2):
                    c.P(x, y, "floorwood", 4)
                else:
                    c.P(x, y, "cedar", 3)

        # B) Curved 3/4 Cylindrical Pine Bark Front Face
        for y in range(y_bevel + 1, y_bot + 1):
            fy = y - (y_bevel + 1)
            # Chunky 6-8px staggered pine bark plates separated by 1-2px deep crevices
            plate_row = fy // 3
            plate_x = (x + plate_row * 4) // 7
            in_v_crevice = ((x + plate_row * 4) % 7) == 0 and fy < front_h - 1
            in_h_crevice = (fy in (3, 6)) and ((plate_x + plate_row) % 2 == 0)

            if fy == 0:
                # Upper bark lip shadow right under the bevel
                c.P(x, y, "wood", 2 if (x // 5) % 2 else 3)
            elif fy >= (y_bot - y_bevel - 1):
                # Deep cylindrical underside shadow edge
                c.P(x, y, "darkwood", 0)
            elif fy == (y_bot - y_bevel - 2):
                c.P(x, y, "darkwood", 1)
            elif in_v_crevice or in_h_crevice:
                c.P(x, y, "darkwood", 1)
            else:
                # Lit upper-mid bark scale vs lower-mid shaded bark scale
                base_t = 4 if fy <= 2 else (3 if fy <= 5 else 2)
                if (plate_x + plate_row) % 3 == 0:
                    c.P(x, y, "wood", min(5, base_t + 1))
                else:
                    c.P(x, y, "wood", base_t)

    # ── 3. Flared Left Root Buttress Claws & Right 3/4 Cut Cross-Section ──
    # Chunky 3-4px root claws gripping the left abutment rocks
    for dx, dy in ((0, 0), (1, 0), (2, 1), (3, 1), (4, 2)):
        c.R(5 + dx, 18 + dy, 3, 2, "wood", 4)
        c.R(5 + dx, 20 + dy, 3, 2, "darkwood", 2)
        c.P(5 + dx, 22 + dy, "darkwood", 0)
    for dx, dy in ((0, 0), (1, 1), (2, 1), (3, 2)):
        c.R(9 + dx, 22 + dy, 3, 2, "wood", 3)
        c.R(9 + dx, 24 + dy, 3, 2, "darkwood", 1)

    # Broken stub branch jutting from front-left-center of trunk (4px chunky thickness)
    bx, by = 29, 19
    for step in range(5):
        c.R(bx + step, by + step, 3, 2, "cedar" if step == 4 else "wood", 4)
        c.R(bx + step, by + step + 2, 3, 2, "darkwood", 1)
    # Tiny bright cut tip on broken branch stub
    c.R(33, 23, 2, 2, "cedar", 5)

    # Dark hollow pine knot / burl on front bark face (x=46..51, y=16..21)
    paint_clay_lobe(c, 48.5, 18.5, 3.2, 2.6, "wood", (1, 2, 3, 4))
    c.R(48, 18, 2, 2, "darkwood", 0)
    c.P(47, 17, "cedar", 4)

    # Right end 3/4 elliptical sawed/broken trunk cross-section (x=69..75, y=12..24)
    cx_end, cy_end, rx_end, ry_end = 72.0, 18.0, 3.2, 6.0
    for y in range(12, 25):
        for x in range(69, 76):
            dx = (x + 0.5 - cx_end) / rx_end
            dy = (y + 0.5 - cy_end) / ry_end
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.72:
                    # Bark collar around cut face (sel-out: lit top, dark bottom-right)
                    c.P(x, y, "darkwood" if dy > 0.1 else "wood", 1 if (dx + dy > 0) else 3)
                elif d < 0.16:
                    # Dark heartwood pith core
                    c.P(x, y, "wood", 2)
                elif 0.34 <= d <= 0.52:
                    # Growth ring band
                    c.P(x, y, "floorwood", 3)
                else:
                    # Pale weathered sapwood cut plane
                    c.P(x, y, "cedar", 5 if (dx + dy < 0) else 4)

    # ── 4. Multi-Lobed 3D Damp Moss Cushions & Hanging Curtains (7 overlapping masses) ──
    # Moss clusters draped over north rim, creeping onto top plane & hanging down front bark
    moss_lobes = [
        # (cx, cy, rx, ry, mat, (t_sh, t_mid, t_lit, t_hi))
        (17.5, 12.0, 4.8, 3.2, "midori", (2, 3, 5, 6)),
        (22.5, 14.5, 4.2, 3.4, "moss", (1, 2, 4, 5)),
        (36.0, 10.5, 5.5, 3.0, "midori", (2, 4, 5, 6)),
        (41.5, 13.0, 4.2, 3.2, "moss", (1, 3, 4, 5)),
        (55.5, 11.5, 5.2, 3.2, "midori", (2, 4, 5, 6)),
        (60.5, 14.5, 4.5, 3.5, "moss", (1, 2, 4, 5)),
        (67.5, 15.0, 4.2, 3.0, "midori", (2, 3, 4, 5)),
    ]
    for cx, cy, rx, ry, mat, tones in moss_lobes:
        paint_clay_lobe(c, cx, cy, rx, ry, mat, tones, shade_se=True)

    # Organic multi-lobed hanging moss beards draping down the shaded front bark
    hanging_beards = [
        # Upper bridge lobe -> lower tapered droplet lobe (organic clay volumes, not vertical bars)
        (21.5, 17.5, 3.2, 2.8, "midori", (1, 2, 4, 5)),
        (22.0, 20.5, 2.2, 2.3, "midori", (1, 2, 3, 4)),
        (25.0, 18.5, 2.3, 2.4, "moss", (1, 2, 3, 4)),
        (39.5, 15.8, 3.0, 2.6, "midori", (1, 2, 4, 5)),
        (40.0, 18.5, 2.1, 2.2, "moss", (0, 2, 3, 4)),
        (58.5, 17.2, 3.2, 2.8, "midori", (1, 2, 4, 5)),
        (59.0, 20.4, 2.2, 2.4, "midori", (1, 2, 3, 4)),
        (62.0, 18.5, 2.3, 2.4, "moss", (1, 2, 3, 4)),
    ]
    for cx, cy, rx, ry, mat, tones in hanging_beards:
        paint_clay_lobe(c, cx, cy, rx, ry, mat, tones, shade_se=True)

    # Moss patches & damp turf cushions nestled on left and right stone abutments
    paint_clay_lobe(c, 6.5, 16.5, 3.5, 2.2, "moss", (1, 2, 4, 5))
    paint_clay_lobe(c, 73.0, 15.5, 3.8, 2.3, "midori", (2, 3, 5, 6))

    # ── 5. Occult Forest Accents: Cinnabar Bloodcap Shelf Fungi & Talisman Stake ──
    # Two chunky 3-4px crimson bracket fungi sprouting on damp right-center bark
    # Cap 1 (x=51..54, y=18..20)
    c.R(51, 18, 4, 1, "red", 4)
    c.P(51, 18, "red", 5)
    c.R(50, 19, 5, 1, "maple", 4)
    c.R(51, 20, 4, 1, "maple", 1)  # Dark gill underside
    # Cap 2 (x=54..57, y=20..22)
    c.R(54, 20, 3, 1, "red", 4)
    c.R(54, 21, 4, 1, "maple", 3)
    c.R(54, 22, 3, 1, "maple", 1)

    # Small weathered ritual talisman stake (부적 말뚝) driven into left bridgehead (x=11..16, y=2..19)
    # 5px chunky carved wooden post with 3/4 beveled top cap
    sx, sy, sw, sh = 11, 3, 5, 16
    # 3/4 top bevel cap of stake (y=2..4) — open sunlit top-left, no dark top outline
    c.R(sx + 1, sy - 1, sw - 1, 1, "cedar", 5)
    c.R(sx, sy, sw, 2, "cedar", 6)
    c.P(sx + sw - 1, sy, "cedar", 4)
    c.HL(sx, sy + 1, sw, "floorwood", 5)
    # Stake vertical shaft (left lit, center mid, right shaded + dark sel-out on right)
    for dy in range(2, sh):
        py = sy + dy
        c.P(sx, py, "floorwood", 4)
        c.P(sx + 1, py, "floorwood", 3)
        c.P(sx + 2, py, "wood", 3)
        c.P(sx + 3, py, "wood", 2)
        c.P(sx + 4, py, "darkwood", 1)
    # Stake embedded base crease on the log/earth bank
    c.HL(sx, sy + sh, sw, "darkwood", 0)

    # Braided 2px straw ritual cord (금줄 매듭) tied around upper stake (y=5..6)
    c.R(sx - 1, 5, sw + 2, 2, "straw", 4)
    c.P(sx - 1, 5, "straw", 5)
    c.P(sx + 1, 5, "straw", 5)
    c.P(sx + sw, 6, "straw", 2)
    c.HL(sx, 7, sw, "darkwood", 1)  # Under-cord cast shadow

    # Fluttering weathered Korean hanji paper talisman (6x10 px, x=12..17, y=7..16)
    # Slightly angled bottom-right flutter overlapping stake front
    tx, ty_tal = 12, 7
    for dy in range(10):
        shift = 1 if dy >= 6 else 0
        for dx in range(6):
            px, py = tx + shift + dx, ty_tal + dy
            if dx == 5 or dy == 9:
                # Shaded paper edge (warm aged paper shadow, not pitch black)
                c.P(px, py, "yellow", 2)
            elif dx == 0 or dy == 0:
                # Sunlit top-left paper catchlight
                c.P(px, py, "yellow", 5)
            else:
                c.P(px, py, "yellow", 4 if (dx + dy < 7) else 3)

    # Bold chunky 2px cinnabar-red (주사) ritual seal glyphs on the paper talisman
    c.R(tx + 2, ty_tal + 1, 2, 2, "maple", 4)
    c.R(tx + 1, ty_tal + 4, 3, 2, "red", 3)
    c.R(tx + 3, ty_tal + 7, 2, 2, "maple", 3)

    # ── 6. Grounded 2px Contact Shadows & Suspended Ravine Underside Shadow ──
    # Continuous 2px contact shadow following the exact bottom contour of stones & log span
    for x in range(3, 78):
        col_max_y = -1
        for y in range(29, 14, -1):
            if c.on(x, y):
                col_max_y = y
                break
        if col_max_y >= 0:
            sh_h = 1 if x in (3, 77) else 2
            c.foot_shadow(x, col_max_y + 1, 1, h=sh_h, mat="ink", t=0)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)

    targets = {
        "oz-w05-log-ravine-bridge": build_log_ravine_bridge,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
