#!/usr/bin/env python3
"""Author 100% original Fable-DNA medieval building parts kit from scratch.

Generates all 12 pilot architecture parts (plus seamless `beam.png` for pure
zero-fallback timber framing in `rb.py`) into `tiledata/fable-dna-pilot/parts/`,
strictly locked to `tiledata/beodeul-ref-buildings/ramps.json` (`pv=0`, `av=0`,
`#000000` = 0px), along with a 4x visual inspection sheet.
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
RAMPS_PATH = ROOT / "tiledata" / "beodeul-ref-buildings" / "ramps.json"
OUT_DIR = ROOT / "tiledata" / "fable-dna-pilot" / "parts"
SHEET_PATH = ROOT / "tiledata" / "fable-dna-pilot" / "parts_sheet_4x.png"


def hx(c: str) -> tuple[int, int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), 255)


class Palette:
    def __init__(self, ramps_path: Path) -> None:
        raw = json.loads(ramps_path.read_text(encoding="utf-8"))["ramps"]
        self.ramps: dict[str, list[tuple[int, int, int, int]]] = {
            k: [hx(c) for c in v] for k, v in raw.items()
        }

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]


def new_canvas(w: int, h: int) -> np.ndarray:
    return np.zeros((h, w, 4), dtype=np.uint8)


def put_px(a: np.ndarray, x: int, y: int, col: tuple[int, int, int, int], wrap: bool = False) -> None:
    h, w = a.shape[:2]
    if wrap:
        a[y % h, x % w] = col
    elif 0 <= x < w and 0 <= y < h:
        a[y, x] = col


def partition_sum(total: int, choices: list[int], rng: random.Random) -> list[int]:
    while True:
        out: list[int] = []
        s = 0
        while s < total:
            v = rng.choice(choices)
            out.append(v)
            s += v
        if s == total and all(out[i] != out[(i + 1) % len(out)] for i in range(len(out))):
            return out


def gen_shingle(P: Palette) -> np.ndarray:
    """48x48 horizontally & vertically seamless staggered weathered wood shingles.

    Features hand-split tapered wooden shakes with subtle 1px stepped butt edges
    and vertical wood grain streaks so roofs read as overlapping wooden shingles
    rather than masonry bricks.
    """
    W, H = 48, 48
    a = new_canvas(W, H)
    rng = random.Random(20261215)

    # 8 courses x 6px = 48px, ensuring joints never align vertically (nor straddle x=0/47 seam)
    courses: list[list[tuple[int, int]]] = []
    joint_sets: list[set[int]] = []
    for c_idx in range(8):
        for _ in range(600):
            widths = partition_sum(W, [6, 6, 7, 7, 8, 8, 9], rng)
            off = (3 + c_idx * 11 + rng.randrange(0, 5)) % W
            spans: list[tuple[int, int]] = []
            joints: set[int] = set()
            x = off
            for w in widths:
                spans.append((x % W, w))
                joints.add((x + w - 1) % W)
                x += w
            # Keep vertical seams off x=47/0 boundary for ultra-smooth wrap_dl
            if 47 in joints or 0 in joints:
                continue
            prev_bad = False
            if joint_sets:
                for j in joints:
                    if j in joint_sets[-1] or ((j - 1) % W) in joint_sets[-1] or ((j + 1) % W) in joint_sets[-1]:
                        prev_bad = True
                        break
            if c_idx == 7 and not prev_bad:
                for j in joints:
                    if j in joint_sets[0] or ((j - 1) % W) in joint_sets[0] or ((j + 1) % W) in joint_sets[0]:
                        prev_bad = True
                        break
            if not prev_bad:
                courses.append(spans)
                joint_sets.append(joints)
                break

    for c_idx, spans in enumerate(courses):
        y0 = c_idx * 6
        for s_idx, (x0, sw) in enumerate(spans):
            # Vary shake weathering: sun-bleached (5), warm cedar (4), or shaded heartwood (3)
            tone = rng.choice([3, 4, 4, 4, 5, 5])
            grain_dx = rng.randrange(2, max(3, sw - 2))
            # Stepped butt profile: some shakes hang full 6px, some step up 1px at corners/half
            short_butt = (s_idx + c_idx) % 4 == 1
            split_notch = sw >= 8 and (s_idx * 3 + c_idx) % 5 == 0

            for dy in range(6):
                y = (y0 + dy) % H
                for dx in range(sw):
                    x = (x0 + dx) % W
                    is_seam = dx == sw - 1
                    if is_seam:
                        # Tapered vertical shake gap (darker toward bottom butt)
                        t = 2 if dy == 0 else (1 if dy in (1, 2) else 0)
                        a[y, x] = P.c("roof", t)
                        continue

                    if dy == 5:
                        # Staggered horizontal overlap shadow line every 6px
                        if short_butt and 1 <= dx <= sw - 3:
                            t = 1 if dx == 1 else 0
                        else:
                            t = 0
                        a[y, x] = P.c("roof", t)
                    elif dy == 0:
                        # Soft tucked cast shadow under upper course's overhanging butt
                        t = max(2, tone - 1) if dx <= 1 else max(1, tone - 2)
                        a[y, x] = P.c("roof", t)
                    elif dy == 1:
                        # Upper sunlit wood shake plane with vertical grain start
                        if dx == grain_dx:
                            t = tone
                        elif dx <= (sw // 2):
                            t = min(6, tone + 1)
                        else:
                            t = tone
                        a[y, x] = P.c("roof", t)
                    elif dy == 2:
                        # Cohesive 2x2 painterly body cluster + vertical grain streak
                        if dx == 0:
                            t = min(6, tone + 1)
                        elif dx == grain_dx:
                            t = max(2, tone - 1)
                        else:
                            t = tone
                        a[y, x] = P.c("roof", t)
                    elif dy == 3:
                        # Mid-lower shake plane tapering in warmth
                        if dx == grain_dx:
                            t = max(2, tone - 1)
                        elif short_butt and dx >= sw - 3:
                            t = max(2, tone - 1)
                        else:
                            t = tone if dx <= (sw // 2) else max(2, tone - 1)
                        a[y, x] = P.c("roof", t)
                    else:  # dy == 4
                        # Worn shake butt lip with occasional split notch & corner chamfer
                        if short_butt:
                            t = 0 if dx >= 2 else 1
                        elif split_notch and dx == grain_dx:
                            t = 0
                        elif dx in (0, sw - 2):
                            t = 1 if dx == sw - 2 else max(2, tone - 1)
                        else:
                            t = max(2, tone - 1) if dx <= 2 else max(1, tone - 2)
                        a[y, x] = P.c("roof", t)

    # Sparse organic moss flecks tucked into damp shake crevices
    moss_spots = [(6, 10), (22, 22), (38, 4), (15, 34), (31, 40), (43, 28)]
    for idx, (mx, my) in enumerate(moss_spots):
        put_px(a, mx, my, P.c("moss", 0), wrap=True)
        put_px(a, mx + 1, my, P.c("moss", 1 if idx % 2 == 0 else 0), wrap=True)
        if idx % 3 == 0:
            put_px(a, mx, my - 1, P.c("moss", 2), wrap=True)

    return a


def gen_stone(P: Palette) -> np.ndarray:
    """48x32 horizontally & vertically seamless medieval coursed ashlar/fieldstone.

    Crafted with tightly fitted dressed/fieldstone blocks, warm rose-mauve planar
    cores, soft bevel transitions (so stones read as solid load-bearing masonry
    rather than bright isolated pebbles), and deep plum mortar pockets at corners.
    """
    W, H = 48, 32
    a = new_canvas(W, H)
    rng = random.Random(314159)

    # Plum mortar bed base (stone:1 #4d2338 & stone:2 #703f57, reserving stone:0 for deep pockets)
    for y in range(H):
        for x in range(W):
            a[y, x] = P.c("stone", 1 if (x + y) % 2 == 0 else 2)

    # 7 fitted courses summing to 32px: 5 + 4 + 5 + 4 + 5 + 4 + 5 = 32
    course_heights = [5, 4, 5, 4, 5, 4, 5]
    y_cursor = 0
    prev_joints: set[int] = set()
    first_joints: set[int] = set()

    for c_idx, ch in enumerate(course_heights):
        for _ in range(800):
            widths = partition_sum(W, [6, 7, 7, 8, 8, 9, 10], rng)
            off = (4 + c_idx * 11 + rng.randrange(0, 5)) % W
            spans: list[tuple[int, int]] = []
            joints: set[int] = set()
            x = off
            for w in widths:
                spans.append((x % W, w))
                joints.add((x + w - 1) % W)
                x += w
            # Avoid vertical mortar joints right on x=47 or x=0 so wrap_dl is super low
            if 47 in joints or 0 in joints or 1 in joints:
                continue
            clash = any(
                (j in prev_joints) or (((j - 1) % W) in prev_joints) or (((j + 1) % W) in prev_joints)
                for j in joints
            )
            if c_idx == len(course_heights) - 1 and not clash:
                clash = any(
                    (j in first_joints) or (((j - 1) % W) in first_joints) or (((j + 1) % W) in first_joints)
                    for j in joints
                )
            if not clash:
                if c_idx == 0:
                    first_joints = joints
                prev_joints = joints
                break

        for s_idx, (x0, sw) in enumerate(spans):
            sh = ch - 1  # 1px horizontal mortar bed below each course
            sw_inner = sw - 1  # 1px vertical mortar joint on right

            # Balanced medieval stone families (grounded mauve-grey & warm rose-ashlar)
            fam = (c_idx * 3 + s_idx * 2) % 6
            if fam == 0:
                crown, hi, body, shade, edge = 7, 6, 5, 4, 3
            elif fam in (1, 4):
                crown, hi, body, shade, edge = 6, 5, 4, 3, 2
            elif fam in (2, 5):
                crown, hi, body, shade, edge = 6, 5, 5, 3, 2
            else:
                crown, hi, body, shade, edge = 5, 4, 3, 3, 2

            for dy in range(sh):
                y = (y_cursor + dy) % H
                for dx in range(sw_inner):
                    x = (x0 + dx) % W
                    # Subtle rounded corner chamfers into plum mortar (graduated, not harsh)
                    if dy == 0 and dx == 0:
                        a[y, x] = P.c("stone", shade)
                        continue
                    if dy == 0 and dx == sw_inner - 1:
                        a[y, x] = P.c("stone", 2)
                        continue
                    if dy == sh - 1 and dx == 0:
                        a[y, x] = P.c("stone", 2)
                        continue
                    if dy == sh - 1 and dx == sw_inner - 1:
                        a[y, x] = P.c("stone", 1)
                        continue

                    # Top-left sunlit bevel -> cohesive planar core -> lower-right shadow bevel
                    if dy == 0:
                        if dx in (1, 2):
                            t = crown
                        elif dx <= (sw_inner * 2) // 3:
                            t = hi
                        else:
                            t = body
                    elif dy == sh - 1:
                        t = edge if dx >= sw_inner - 2 else shade
                    elif dx == 0:
                        t = hi if dy == 1 else body
                    elif dx == sw_inner - 1:
                        t = edge
                    else:
                        # Solid stone core with gentle lower-right falloff
                        t = body if (dy < sh - 2 or dx < sw_inner - 3) else shade
                    a[y, x] = P.c("stone", t)

            # Vertical mortar joint (1px) & horizontal mortar bed (1px) with dark violet-ink pockets
            jx = (x0 + sw - 1) % W
            by = (y_cursor + ch - 1) % H
            for dy in range(sh):
                # Graduated vertical joint: stone:2 at top, stone:1 mid, stone:0 at base corner
                jt = 2 if dy == 0 else (0 if dy == sh - 1 else 1)
                put_px(a, jx, y_cursor + dy, P.c("stone", jt), wrap=True)
            for dx in range(sw):
                # Deep violet-ink (#2b203f) in triple-junction pockets & under stone bellies
                if dx in (sw - 1, sw - 2, 0) or (dx % 3 == 1):
                    mt = 0
                else:
                    mt = 1
                put_px(a, x0 + dx, by, P.c("stone", mt), wrap=True)

        y_cursor += ch

    return a


def gen_plaster(P: Palette) -> np.ndarray:
    """32x32 seamless calm warm aged cream lime plaster (no distracting dark blobs)."""
    W, H = 32, 32
    a = new_canvas(W, H)

    # Gentle periodic limewash warmth (tones 4, 5, 6 only in base wash)
    for y in range(H):
        ty = 2.0 * math.pi * y / H
        for x in range(W):
            tx = 2.0 * math.pi * x / W
            wave = (
                0.45 * math.sin(tx + 0.5 * ty)
                + 0.35 * math.cos(ty - 0.6 * tx)
                + 0.20 * math.sin(2.0 * tx + ty + 0.8)
            )
            if wave > 0.38:
                t = 6  # #f4ddcc warm sunlit cream
            elif wave > -0.32:
                t = 5  # #ecd6c6 primary calm plaster
            else:
                t = 4  # #e5d4c3 soft shaded cream
            a[y, x] = P.c("plaster", t)

    # Delicate horizontal trowel whispers (2-3px wide, subtle tone 3 #c8b5a8)
    whispers = [(4, 6, 3), (19, 13, 2), (10, 22, 3), (25, 28, 2)]
    for sx, sy, slen in whispers:
        for i in range(slen):
            put_px(a, sx + i, sy, P.c("plaster", 3), wrap=True)

    return a


def gen_ridge(P: Palette) -> np.ndarray:
    """48x6 horizontally seamless capped wooden/shingle roof ridge beam."""
    W, H = 48, 6
    a = new_canvas(W, H)
    # Offset lap joints away from x=0/47 so wrap seam is inside a smooth cap span
    lap_xs = {4, 12, 20, 28, 36, 44}
    for x in range(W):
        is_lap = x in lap_xs
        after_lap = ((x - 1) % W) in lap_xs
        before_lap = ((x + 1) % W) in lap_xs
        seg_pos = (x - 4) % 8

        a[0, x] = P.c("roof", 1 if after_lap else 0)
        if is_lap:
            a[1, x] = P.c("roof", 3)
        elif after_lap or seg_pos in (1, 2, 3):
            a[1, x] = P.c("roof", 6)
        else:
            a[1, x] = P.c("roof", 5)

        if is_lap:
            a[2, x] = P.c("roof", 2)
        elif after_lap:
            a[2, x] = P.c("roof", 6)
        else:
            a[2, x] = P.c("roof", 5 if seg_pos < 5 else 4)

        a[3, x] = P.c("roof", 2 if is_lap else (4 if seg_pos < 4 else 3))
        a[4, x] = P.c("roof", 0 if (is_lap or before_lap) else (2 if seg_pos < 5 else 1))
        a[5, x] = P.c("roof", 0 if not after_lap else 1)

    return a


def gen_eave(P: Palette) -> np.ndarray:
    """48x8 horizontally seamless overhanging staggered shingle eave fascia."""
    W, H = 48, 8
    a = new_canvas(W, H)
    # Offset x0 = 3 so x=0 and x=47 sit smoothly inside the first shingle tooth (wrap_dl ~ 6!)
    widths = [7, 6, 7, 7, 7, 8, 6]
    tones = [4, 5, 3, 5, 4, 3, 4]
    x0 = 3
    for idx, (sw, tone) in enumerate(zip(widths, tones)):
        for dx in range(sw):
            x = (x0 + dx) % W
            seam = dx == sw - 1
            edge_l = dx == 0
            # Rows 0..4: overhanging lower shingle fascia course (opaque)
            a[0, x] = P.c("roof", 1 if seam else (min(6, tone + 1) if edge_l else tone))
            a[1, x] = P.c("roof", 0 if seam else (min(6, tone + 1) if dx <= 2 else tone))
            a[2, x] = P.c("roof", 0 if seam else (tone if dx <= 2 else max(2, tone - 1)))
            a[3, x] = P.c("roof", 0 if seam else max(2, tone - 1))
            a[4, x] = P.c("roof", 0 if (seam or dx == sw - 2) else max(1, tone - 2))
            # Row 5: dark scalloped bottom lip (100% opaque so rb.py ev[:6] has zero holes)
            a[5, x] = P.c("roof", 0 if (seam or edge_l) else (2 if idx % 2 == 0 and dx in (1, 2) else 1))
            # Rows 6..7: scalloped hanging shingle teeth over transparent bottom
            if 1 <= dx <= sw - 2:
                a[6, x] = P.c("roof", 1 if (1 < dx < sw - 2) else 0)
            if 2 <= dx <= sw - 3:
                a[7, x] = P.c("roof", 0)
        x0 += sw

    # Subtle green moss tufts near damp eave drip edge (away from x=0/47 wrap edge)
    for mx, my, mt in [(6, 3, 1), (7, 4, 0), (25, 4, 0), (26, 3, 2), (41, 4, 1)]:
        a[my, mx % W] = P.c("moss", mt)

    return a


def gen_beam(P: Palette) -> np.ndarray:
    """48x5 horizontally seamless continuous oak timber beam (smooth horizontal grain)."""
    W, H = 48, 5
    a = new_canvas(W, H)
    for x in range(W):
        # Continuous long horizontal timber grain (no chopping every 16px!)
        wave = math.sin(2.0 * math.pi * x / 24.0) + 0.5 * math.cos(2.0 * math.pi * x / 16.0)
        peg = x in (12, 36)

        # Row 0: sunlit top chamfer (rotates to sunlit left edge on vertical posts!)
        a[0, x] = P.c("timber", 6 if wave > 0.55 else 5)
        # Row 1: upper warm heartwood
        a[1, x] = P.c("timber", 5 if (wave > 0.15 or peg) else 4)
        # Row 2: mid oak core with subtle oak peg highlight
        a[2, x] = P.c("timber", 5 if peg else (4 if wave > 0.65 else 3))
        # Row 3: lower shaded wood grain
        a[3, x] = P.c("timber", 1 if (peg or wave < -0.55) else 2)
        # Row 4: crisp dark bottom ink border
        a[4, x] = P.c("timber", 0 if x % 6 != 0 else 1)
    return a


def gen_archdoor(P: Palette) -> np.ndarray:
    """16x30 heavy arched medieval timber doorway with stone voussoir surround."""
    W, H = 16, 30
    a = new_canvas(W, H)
    cx, cy = 7.5, 8.0

    for y in range(H):
        for x in range(W):
            # Worn stone threshold step at bottom (y = 28..29)
            if y == 28:
                t = 0 if x in (0, W - 1) else (6 if 4 <= x <= 10 else 5)
                a[y, x] = P.c("stone", t)
                continue
            if y == 29:
                t = 0 if x in (0, W - 1) or x % 4 == 0 else 2
                a[y, x] = P.c("stone", t)
                continue

            if y <= 8:
                dx = x - cx
                dy = (y - cy) * 1.02
                r = math.hypot(dx, dy)
                if r > 8.15:
                    continue  # Transparent corners outside arch top
                in_door = r < 4.85
                in_reveal = 4.85 <= r < 5.55
                in_outer_ink = r >= 7.35
            else:
                in_door = 3 <= x <= 12
                in_reveal = (x == 3 and y < 28)
                in_outer_ink = x in (0, 15)

            if in_outer_ink:
                a[y, x] = P.c("roof", 0)
            elif not in_door and not in_reveal:
                if y <= 8:
                    ang = math.atan2(cy - y, x - cx)
                    if 6 <= x <= 9 and 1 <= y <= 4:
                        t = 7 if (x <= 7 and y <= 2) else (6 if x <= 8 else 4)
                    elif int(round(ang * 5.2)) % 2 == 0 and abs(ang - math.pi / 2) > 0.28 and (x + y) % 3 == 0:
                        t = 1
                    else:
                        t = 6 if x < 6 else (5 if x < 10 else 3)
                else:
                    if y in (12, 17, 22):
                        t = 1
                    elif x < 3:
                        t = 6 if x == 1 else 5
                    else:
                        t = 4 if x == 13 else 3
                a[y, x] = P.c("stone", t)
            elif in_reveal:
                a[y, x] = P.c("timber", 0)
            else:
                # Heavy vertical oak planks (x = 4..12, y = 4..27)
                if x in (6, 9) or y == 27:
                    a[y, x] = P.c("timber", 0)
                else:
                    base = 4 if x <= 5 else (3 if x <= 8 else 2)
                    if y <= 9:
                        base = max(1, base - 1)
                    elif (x + y // 2) % 5 == 0:
                        base = min(5, base + 1)
                    a[y, x] = P.c("timber", base)

    # Wrought-iron hinge straps & ring pull
    for hy in (11, 21):
        for hx_ in range(3, 10):
            a[hy, hx_] = P.c("iron", 6 if hx_ in (4, 7) else 4)
            a[hy + 1, hx_] = P.c("iron", 1)
        a[hy, 10] = P.c("iron", 5)

    a[15, 10] = P.c("iron", 7)
    a[15, 11] = P.c("iron", 5)
    a[16, 10] = P.c("iron", 4)
    a[16, 11] = P.c("timber", 0)
    a[17, 10] = P.c("iron", 6)
    a[17, 11] = P.c("iron", 3)

    return a


def gen_bigarch(P: Palette) -> np.ndarray:
    """28x26 grand arched stone sanctuary window with deep indigo leaded glass."""
    W, H = 28, 26
    a = new_canvas(W, H)
    cx, cy = 13.5, 11.5

    for y in range(23):
        for x in range(W):
            if y <= 11:
                dx = x - cx
                dy = (y - cy) * 1.06
                r = math.hypot(dx, dy)
                if r > 14.05:
                    continue  # Transparent top corners
                outer_ink = r >= 13.1
                in_stone = 9.7 <= r < 13.1
                in_reveal = 8.9 <= r < 9.7 and (dx < 2 or dy < -2)
            else:
                if x in (0, W - 1):
                    a[y, x] = P.c("stone", 0)
                    continue
                outer_ink = False
                in_stone = x <= 3 or x >= 24
                in_reveal = x == 4

            if outer_ink:
                a[y, x] = P.c("stone", 0)
            elif in_stone:
                if y <= 11:
                    if 12 <= x <= 15 and 1 <= y <= 4:
                        t = 7 if (x <= 13 and y <= 2) else (6 if x <= 14 else 4)
                    else:
                        ang = math.atan2(cy - y, x - cx)
                        sector = int((ang / math.pi) * 9.0)
                        ang_prev = math.atan2(cy - y, (x - 0.8) - cx)
                        is_joint = int((ang_prev / math.pi) * 9.0) != sector
                        if is_joint:
                            t = 1
                        else:
                            t = 6 if x < 11 else (5 if x < 18 else (4 if x < 23 else 3))
                else:
                    if y in (15, 19):
                        t = 1
                    elif x <= 3:
                        t = 6 if x == 1 else (5 if x == 2 else 4)
                    else:
                        t = 5 if x == 24 else (4 if x == 25 else 2)
                a[y, x] = P.c("stone", t)
            elif in_reveal:
                a[y, x] = P.c("glass", 0)
            else:
                # Deep midnight-indigo leaded diamond/grid glass (restrained medieval sheen!)
                if (x + y) % 5 == 0 or (x - y) % 5 == 0 or y == 16:
                    a[y, x] = P.c("glass", 0)
                else:
                    diag = x + y
                    if diag in (19, 20, 29):
                        t = 4  # Soft royal-indigo inner glow (#524cb1)
                    elif y < 10:
                        t = 2  # Deep upper vault indigo (#201e45)
                    else:
                        t = 3 if (x // 2 + y // 2) % 2 == 0 else 1
                    a[y, x] = P.c("glass", t)

    # Central carved stone mullion + twin sub-arch Y-tracery + top oculus
    for y in range(10, 23):
        a[y, 13] = P.c("stone", 5 if y > 11 else 4)
        a[y, 14] = P.c("stone", 2)
    tracery_pts = [
        (12, 9, 5), (11, 8, 5), (10, 8, 4), (9, 9, 4), (8, 10, 3), (7, 11, 3), (6, 11, 2),
        (15, 9, 4), (16, 8, 4), (17, 8, 3), (18, 9, 3), (19, 10, 2), (20, 11, 2), (21, 11, 1),
        (12, 5, 5), (13, 5, 6), (14, 5, 4), (15, 5, 3),
        (11, 6, 5), (16, 6, 3), (11, 7, 4), (16, 7, 2),
    ]
    for tx, ty, tt in tracery_pts:
        a[ty, tx] = P.c("stone", tt)

    # Delicate jewel-like specular glints (restrained, authentic medieval glass)
    for gx, gy, gt in [
        (7, 13, 6), (8, 14, 5), (9, 15, 4),
        (17, 14, 5), (18, 15, 6), (19, 16, 4),
        (13, 6, 6), (14, 7, 5),
    ]:
        a[gy, gx] = P.c("glass", gt)

    # Sturdy projecting carved stone sill & corbels (y = 23..25)
    for x in range(W):
        a[23, x] = P.c("stone", 0 if x in (0, W - 1) else (7 if x < 14 else 6))
        a[24, x] = P.c("stone", 0 if x in (0, W - 1) else (5 if x < 16 else 3))
        if x in (0, 1, W - 2, W - 1):
            continue
        a[25, x] = P.c("stone", 3 if x in (5, 6, 21, 22) else 0)

    return a


def gen_dormer(P: Palette) -> np.ndarray:
    """22x26 projecting gable roof dormer (roof ramp hood + timber + plaster + glass)."""
    W, H = 22, 26
    a = new_canvas(W, H)
    for x in range(W):
        dist = int(abs(x - 10.5) + 0.5)  # 1..11
        y_top = dist                      # Apex at y=1 (x=10,11), eaves at y=11 (x=0,21)
        y_hood_bot = y_top + 5

        # 1) Pitched mini-roof hood in `roof` ramp (auto-recolored by rb.py)
        for y in range(y_top, min(H, y_hood_bot)):
            dy = y - y_top
            if x in (0, W - 1):
                t = 5 if x == 0 and dy > 0 else 0
            elif dy == 0:
                t = 6 if x <= 10 else 1
            elif x == 10:
                t = 6 if dy < 4 else 5
            elif x == 11:
                t = 2 if dy < 4 else 1
            elif x < 10:
                t = 5 if dy in (1, 2) else (4 if dy < 4 else 3)
            else:
                t = 3 if (dy == 1 and x < 17) else (2 if dy < 4 else 1)
            a[y, x] = P.c("roof", t)

        # 2) Timber bargeboard chevron directly beneath roof hood
        if 1 <= x <= W - 2:
            yb0 = y_hood_bot
            if yb0 < 23:
                a[yb0, x] = P.c("timber", 5 if x <= 10 else 3)
            if yb0 + 1 < 23:
                a[yb0 + 1, x] = P.c("timber", 3 if x <= 10 else 1)
            if yb0 + 2 < 23 and 3 <= x <= 18:
                a[yb0 + 2, x] = P.c("timber", 0)

    # 3) Dormer wall box: timber corner posts + plaster gable tympanum & cheeks
    for y in range(8, 23):
        for x in range(3, 19):
            dist = int(abs(x - 10.5) + 0.5)
            wall_start = dist + 7
            if y < wall_start:
                continue
            if x in (3, 4):
                a[y, x] = P.c("timber", 5 if x == 3 else 3)
            elif x in (17, 18):
                a[y, x] = P.c("timber", 2 if x == 17 else 0)
            else:
                a[y, x] = P.c("plaster", 2 if y == wall_start else (5 if x <= 11 else 4))

    # 4) Recessed timber-framed 2-pane casement window (x = 6..15, y = 12..22)
    for y in range(12, 23):
        for x in range(6, 16):
            if y == 12:
                a[y, x] = P.c("timber", 4 if x <= 11 else 2)
            elif x == 6:
                a[y, x] = P.c("timber", 4)
            elif x == 15:
                a[y, x] = P.c("timber", 1)
            elif x in (10, 11) or y == 17:
                a[y, x] = P.c("timber", 3 if x == 10 and y != 17 else 1)
            elif y == 13 or x in (7, 12):
                a[y, x] = P.c("glass", 0)
            else:
                a[y, x] = P.c("glass", 3 if (x + y) % 2 == 0 else 2)

    a[14, 8] = P.c("glass", 6)
    a[15, 9] = P.c("glass", 5)
    a[19, 13] = P.c("glass", 5)
    a[20, 14] = P.c("glass", 4)

    # 5) Projecting oak sill (y = 23) + roof shingle flashing apron (y = 24..25)
    for x in range(2, 20):
        a[23, x] = P.c("timber", 0 if x in (2, 19) else (6 if x <= 11 else 4))
    for x in range(2, 20):
        a[24, x] = P.c("roof", 0 if x in (2, 19) else (2 if x <= 11 else 1))
    for x in range(4, 18):
        if x % 5 != 0:
            a[25, x] = P.c("roof", 0)

    return a


def gen_chimney(P: Palette) -> np.ndarray:
    """14x24 weathered stone chimney with stepped corbelled crown cap & flue shadow."""
    W, H = 14, 24
    a = new_canvas(W, H)

    # 1) Top flue rim & dark flue shadow inside top (y = 0..1, x = 3..10)
    for x in range(3, 11):
        a[0, x] = P.c("stone", 0 if x in (3, 10) else (7 if x <= 6 else 5))
        if 5 <= x <= 8:
            a[1, x] = P.c("stone", 0)
        else:
            a[1, x] = P.c("stone", 0 if x == 10 else (6 if x <= 4 else 3))

    # 2) Wide overhanging corbelled crown cornice (y = 2..5)
    for x in range(W):
        a[2, x] = P.c("stone", 0 if x in (0, W - 1) else (7 if x <= 5 else (6 if x <= 9 else 4)))
        a[3, x] = P.c("stone", 0 if x in (0, W - 1) else (6 if x <= 4 else (5 if x <= 9 else 3)))
    for x in range(1, W - 1):
        a[4, x] = P.c("stone", 0 if x in (1, W - 2) else (2 if x <= 6 else 1))
    for x in range(2, W - 2):
        a[5, x] = P.c("stone", 0 if x >= 8 or x == 2 else 1)

    # 3) Staggered stone masonry shaft (y = 6..21, x = 2..11)
    course_rows = [(6, 9, 6), (10, 13, 8), (14, 17, 5), (18, 21, 7)]
    for y0, y1, split_x in course_rows:
        for y in range(y0, y1 + 1):
            for x in range(2, 12):
                if x == 2:
                    t = 1 if y == y1 else 0
                elif x == 11:
                    t = 0
                elif y == y1:
                    t = 0 if (x == split_x or x >= 9) else 1
                elif x == split_x:
                    t = 0 if y == y1 - 1 else 1
                else:
                    left_stone = x < split_x
                    if y == y0:
                        t = 6 if left_stone else 5
                        if x == 3:
                            t = 7
                    elif x == 10:
                        t = 2
                    else:
                        t = 5 if left_stone else 4
                        if y == y1 - 1 and not left_stone:
                            t = 3
                a[y, x] = P.c("stone", t)

    # 4) Stepped roof flashing collar at base (y = 22..23, x = 1..12)
    for x in range(1, 13):
        a[22, x] = P.c("stone", 0 if x in (1, 12) else (5 if x <= 6 else 3))
        a[23, x] = P.c("stone", 0 if (x in (1, 6, 11, 12)) else 1)

    return a


def gen_win_plain(P: Palette) -> np.ndarray:
    """12x14 opaque medieval timber-framed 4-pane casement window."""
    W, H = 12, 14
    a = new_canvas(W, H)

    for y in range(H):
        for x in range(W):
            if y == 0:
                a[y, x] = P.c("timber", 0 if x > 0 else 1)
            elif y == 1:
                a[y, x] = P.c("timber", 0 if x in (0, W - 1) else (6 if x <= 5 else 4))
            elif y == 12:
                a[y, x] = P.c("timber", 6 if x <= 6 else (5 if x <= 10 else 1))
            elif y == 13:
                a[y, x] = P.c("timber", 0 if x >= 2 else 1)
            elif x == 0:
                a[y, x] = P.c("timber", 0)
            elif x == 1:
                a[y, x] = P.c("timber", 5 if y <= 7 else 4)
            elif x == 10:
                a[y, x] = P.c("timber", 3 if y <= 6 else 2)
            elif x == 11:
                a[y, x] = P.c("timber", 0)
            elif x == 5 and y != 6:
                a[y, x] = P.c("timber", 3)
            elif x == 6 and y != 6:
                a[y, x] = P.c("timber", 1)
            elif y == 6:
                a[y, x] = P.c("timber", 4 if x <= 5 else 2)
            else:
                if y in (2, 7) or x in (2, 7):
                    a[y, x] = P.c("glass", 0)
                else:
                    a[y, x] = P.c("glass", 3 if (x + y) % 2 == 0 else 2)

    a[3, 3] = P.c("glass", 7)
    a[4, 4] = P.c("glass", 5)
    a[3, 8] = P.c("glass", 5)
    a[8, 3] = P.c("glass", 5)
    a[9, 8] = P.c("glass", 6)
    a[10, 9] = P.c("glass", 4)

    return a


def gen_talllattice(P: Palette) -> np.ndarray:
    """10x30 tall narrow gothic lancet window with stone arch & diamond lattice glass."""
    W, H = 10, 30
    a = new_canvas(W, H)

    row_bounds = {
        0: (3, 6),
        1: (2, 7),
        2: (1, 8),
        3: (1, 8),
    }

    for y in range(27):
        xl, xr = row_bounds.get(y, (0, 9))
        for x in range(xl, xr + 1):
            is_outer = x in (xl, xr) or y == 0
            in_glass = (2 <= x <= 7) and (y >= 3) and not (y == 3 and x in (2, 7))
            if not in_glass:
                if is_outer and (x >= 5 or y == 0 or y % 6 == 0):
                    t = 0
                elif y % 6 == 4 and (x <= 1 or x >= 8):
                    t = 1
                elif y <= 2 and 3 <= x <= 5:
                    t = 7 if x <= 4 else 6
                elif x <= 2:
                    t = 6 if x == 1 else 5
                else:
                    t = 4 if x == 8 else 3
                a[y, x] = P.c("stone", t)
            else:
                if x == 2 or y == 3 or (x + y) % 4 == 0 or (x - y) % 4 == 0:
                    a[y, x] = P.c("glass", 0)
                else:
                    if y in (7, 8, 13, 14) and x in (4, 5):
                        t = 5
                    elif y < 17 and (x + y) % 3 == 0:
                        t = 4
                    else:
                        t = 3 if y > 10 else 2
                    a[y, x] = P.c("glass", t)

    a[6, 4] = P.c("glass", 7)
    a[12, 5] = P.c("glass", 6)
    a[18, 4] = P.c("glass", 5)
    a[22, 5] = P.c("glass", 4)

    for x in range(W):
        a[27, x] = P.c("stone", 0 if x in (0, 9) else (7 if x <= 5 else 6))
        a[28, x] = P.c("stone", 0 if x in (0, 9) else (5 if x <= 5 else 3))
    for x in range(1, W - 1):
        a[29, x] = P.c("stone", 0)

    return a


def gen_win_attic(P: Palette) -> np.ndarray:
    """10x10 arched timber-framed attic gable window with cross muntin."""
    W, H = 10, 10
    a = new_canvas(W, H)
    transparent_corners = {(0, 0), (1, 0), (0, 1), (8, 0), (9, 0), (9, 1)}

    for y in range(H):
        for x in range(W):
            if (x, y) in transparent_corners:
                continue
            if y == 8:
                a[y, x] = P.c("timber", 6 if x <= 5 else (4 if x <= 8 else 1))
                continue
            if y == 9:
                a[y, x] = P.c("timber", 0 if 1 <= x <= 8 else 1)
                continue

            is_outer = (
                y == 0
                or x in (0, 9)
                or (y == 1 and x in (1, 8))
            )
            is_frame = is_outer or x in (1, 8) or y == 1 or (y == 2 and x in (2, 7))
            if is_outer:
                a[y, x] = P.c("timber", 0 if (x >= 5 or y == 0) else 1)
            elif is_frame:
                a[y, x] = P.c("timber", 5 if x <= 4 else 3)
            elif x == 4 or y == 5:
                a[y, x] = P.c("timber", 3 if (x == 4 and y < 5) else 2)
            else:
                a[y, x] = P.c("glass", 0 if (y == 2 or x == 2) else 2)

    a[3, 3] = P.c("glass", 6)
    a[4, 6] = P.c("glass", 5)
    a[6, 6] = P.c("glass", 4)
    return a


def build_contact_sheet(parts: dict[str, np.ndarray], scale: int = 4) -> Image.Image:
    """Render a 4x crisp pixel-art inspection sheet over subtle checkerboard background."""
    order = [
        "shingle", "stone", "plaster", "ridge", "eave", "beam",
        "archdoor", "bigarch", "dormer", "chimney", "win-plain", "talllattice", "win-attic",
    ]
    pad = 12
    cols = 4
    cell_w = 56 * scale + pad * 2
    cell_h = 52 * scale + pad * 2
    rows = math.ceil(len(order) / cols)

    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (28, 25, 34, 255))
    for idx, name in enumerate(order):
        if name not in parts:
            continue
        arr = parts[name]
        im = Image.fromarray(arr, "RGBA")
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)

        cx = (idx % cols) * cell_w + (cell_w - up.width) // 2
        cy = (idx // cols) * cell_h + (cell_h - up.height) // 2

        chk = np.zeros((up.height, up.width, 4), dtype=np.uint8)
        yy, xx = np.indices((up.height, up.width))
        even = ((xx // scale) + (yy // scale)) % 2 == 0
        chk[even] = (46, 42, 56, 255)
        chk[~even] = (36, 32, 44, 255)
        bg = Image.fromarray(chk, "RGBA")
        bg.alpha_composite(up)
        sheet.paste(bg, (cx, cy))

    return sheet


def main() -> None:
    P = Palette(RAMPS_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    generators = {
        "shingle": gen_shingle,
        "stone": gen_stone,
        "plaster": gen_plaster,
        "ridge": gen_ridge,
        "eave": gen_eave,
        "archdoor": gen_archdoor,
        "bigarch": gen_bigarch,
        "dormer": gen_dormer,
        "chimney": gen_chimney,
        "win-plain": gen_win_plain,
        "talllattice": gen_talllattice,
        "win-attic": gen_win_attic,
        "beam": gen_beam,
    }

    authored: dict[str, np.ndarray] = {}
    for name, fn in generators.items():
        arr = fn(P)
        authored[name] = arr
        out_file = OUT_DIR / f"{name}.png"
        Image.fromarray(arr, "RGBA").save(out_file)
        print(f"Saved {out_file.relative_to(ROOT)} ({arr.shape[1]}x{arr.shape[0]})")

    sheet = build_contact_sheet(authored, scale=4)
    sheet.save(SHEET_PATH)
    print(f"Saved 4x inspection sheet -> {SHEET_PATH.relative_to(ROOT)} ({sheet.width}x{sheet.height})")


if __name__ == "__main__":
    main()
