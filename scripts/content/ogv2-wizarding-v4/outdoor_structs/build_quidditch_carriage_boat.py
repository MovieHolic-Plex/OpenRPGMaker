#!/usr/bin/env python3
"""Deterministic pixel-art builder for Wave 3B vehicles, Quidditch & boat structures:
5. wz-v2-prop-thestral-carriage.png (80x48)
7. wz-v2-qd-tower-crimson.png (48x96)
8. wz-v2-qd-tower-emerald.png (48x96)
9. wz-v2-qd-tower-cobalt.png (48x96)
10. wz-v2-qd-tower-amber.png (48x96)
11. wz-v2-qd-goal-hoops.png (80x64)
12. wz-v2-prop-magic-boat.png (32x48)
"""

from __future__ import annotations

import math
from palette import Canvas, C, TRANSPARENT, ashlar_stone_color, hash2d


def _draw_spoked_wheel(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    shaded: bool = False,
) -> None:
    """Foreshortened 3/4 iron-rimmed oak & bronze spoked carriage wheel."""
    x0, x1 = int(cx - rx - 1), int(cx + rx + 2)
    y0, y1 = int(cy - ry - 1), int(cy + ry + 2)

    # 8 thin wooden/bronze spokes first
    for deg in (0, 45, 90, 135, 180, 225, 270, 315):
        rad = math.radians(deg)
        steps = int(max(rx, ry))
        for s in range(1, steps):
            px = int(round(cx + math.cos(rad) * (rx - 0.8) * (s / steps)))
            py = int(round(cy + math.sin(rad) * (ry - 0.8) * (s / steps)))
            cv.set(px, py, C("darkwood" if shaded else "wood", 3 if shaded else 5))

    # Iron tire rim + aged oak felloe ring
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if 0.84 <= d <= 1.06:
                # Outer iron tire + inner oak/bronze felloe
                if d >= 0.96:
                    cv.set(x, y, C("kuro", 0 if shaded else 1))
                else:
                    if shaded:
                        cv.set(x, y, C("darkwood", 3 if y < cy else 2))
                    else:
                        cv.set(x, y, C("cha", 5 if (x < cx and y < cy) else 3))
            elif d <= 0.28:
                # Tarnished brass axle hub
                cv.set(x, y, C("cha" if shaded else "yellow", 3 if shaded else 3))


def build_thestral_carriage() -> Canvas:
    """80x48 (5x3 tiles): TRUE 3/4 top-down horseless Victorian coach."""
    cv = Canvas(80, 48)

    # 1. Far-side (north) wheels drawn FIRST in background depth (3/4 foreshortened!)
    _draw_spoked_wheel(cv, cx=20.0, cy=32.5, rx=4.8, ry=5.2, shaded=True)
    _draw_spoked_wheel(cv, cx=56.5, cy=31.0, rx=6.0, ry=6.5, shaded=True)

    # 2. Twin 3/4 separated horseless hitching shafts extending left (x=3..18)
    # Far (north) shaft higher at y=25..27; near (south) shaft lower at y=31..33!
    # Crossbar singletree at x=14..16 connecting the two shafts in 3/4 perspective
    cv.line(5, 25, 17, 27, C("darkwood", 2))
    cv.line(5, 26, 17, 28, C("wood", 3))
    cv.set(4, 25, C("cha", 4))  # brass shaft tip

    cv.line(15, 27, 13, 32, C("kuro", 2))  # iron singletree bar

    cv.line(3, 30, 17, 32, C("wood", 5))
    cv.line(3, 31, 17, 33, C("darkwood", 2))
    cv.set(2, 30, C("yellow", 3))  # front brass harness ring
    cv.set(3, 29, C("cha", 4))

    # Undercarriage iron leaf springs & axle bed (x=16..66, y=31..35)
    for x in range(17, 65):
        if 25 <= x <= 54:
            cv.set(x, 34, C("kuro", 1))
            cv.set(x, 35, C("kuro", 0))
    # Curved iron gooseneck perch at front undercarriage
    cv.line(16, 29, 25, 34, C("kuro", 1))
    cv.line(17, 28, 25, 33, C("steel", 2))

    # 3. Front 3/4 Driver's Box (x=14..26, y=14..29) showing top seat cushion & angled front
    # Footboard & dash apron (x=13..20, y=22..28)
    cv.line(13, 22, 16, 28, C("kuro", 1))
    cv.line(14, 22, 17, 28, C("wood", 4))
    cv.hline(16, 24, 28, C("kuro", 1))
    cv.hline(16, 24, 27, C("kawara", 1))
    # Driver box seat (3/4 top cushion in muted crimson leather + side panel)
    for y in range(15, 20):
        # Parallelogram top cushion sloping down-right in 3/4!
        sx0 = 17 + (y - 15) // 2
        sx1 = 25
        for x in range(sx0, sx1 + 1):
            if y == 15 or x == sx0:
                cv.set(x, y, C("brick", 4))
            else:
                cv.set(x, y, C("brick", 3 if y < 18 else 2))
    # Driver box side panel (x=18..25, y=20..27) with tarnished gold trim
    for y in range(20, 27):
        for x in range(18, 26):
            if y in (20, 26) or x in (18, 25):
                cv.set(x, y, C("cha", 4) if (y == 20 or x == 18) else C("cha", 2))
            else:
                cv.set(x, y, C("kawara", 1 if y < 24 else 0))

    # 4. Coach Cabin Body — 3/4 perspective showing BOTH angled front bulkhead (x=24..28)
    #    AND curved Victorian south body (x=28..72, y=17..34)
    for y in range(17, 35):
        # Curved boat-belly taper at lower corners (y >= 30)
        taper = max(0, (y - 29))
        lx = 24 + taper // 2
        rx = 72 - taper
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 34:
                cv.set(x, y, C("kuro", 0))
            elif x <= 28:
                # 3/4 Front-west angled cabin bulkhead plane (darker shaded slate lacquer)
                cv.set(x, y, C("kawara", 2 if x == lx + 1 else 1))
            else:
                # South main coach facade (deep midnight-slate lacquer)
                if y == 18 or y == 28:
                    # Tarnished brass waist-rail & frieze molding!
                    cv.set(x, y, C("yellow", 2 if (x % 4 != 0) else 3))
                elif y < 28:
                    cv.set(x, y, C("kawara", 2 if y < 22 else 1))
                else:
                    # Lower curved rocker panel
                    cv.set(x, y, C("kawara", 1 if y == 29 else 0))

    # Central crimson-lined door (x=44..54, y=19..33) with gold filigree & glazed window
    for y in range(19, 34):
        for x in range(44, 55):
            if x in (44, 54) or y in (19, 33):
                cv.set(x, y, C("cha", 4 if (x == 44 or y == 19) else 3))
            elif 20 <= y <= 26 and 46 <= x <= 52:
                # Door window: dark glass + draped crimson velvet curtains
                if x in (46, 47, 51, 52) and y <= 24:
                    cv.set(x, y, C("brick", 4 if x in (46, 51) else 2))
                else:
                    cv.set(x, y, C("glass", 2 if (x + y) % 3 == 0 else 1))
            elif y >= 28:
                # Muted crimson door panel + gold crest diamond at center (49, 30..31)
                if abs(x - 49) + abs(y - 30) <= 1:
                    cv.set(x, y, C("yellow", 3))
                else:
                    cv.set(x, y, C("aka", 2 if y < 31 else 1))
    # Brass door handle
    cv.set(52, 28, C("yellow", 4))

    # Flanking quarter-windows (left: x=32..41, right: x=57..66, y=20..26)
    for wx0, wx1 in [(32, 41), (57, 66)]:
        for y in range(20, 27):
            for x in range(wx0, wx1 + 1):
                if x in (wx0, wx1) or y in (20, 26):
                    cv.set(x, y, C("cha", 4 if y == 20 else 3))
                elif x in (wx0 + 1, wx0 + 2, wx1 - 2, wx1 - 1) and y <= 24:
                    cv.set(x, y, C("brick", 3 if x % 2 == 0 else 2))
                else:
                    cv.set(x, y, C("glass", 2 if x == wx0 + 4 and y in (22, 23) else 1))

    # Folding iron boarding step below central door (x=47..51, y=35..38)
    cv.vline(47, 34, 37, C("kuro", 1))
    cv.vline(51, 34, 37, C("kuro", 1))
    cv.hline(46, 52, 38, C("cha", 4))

    # 5. CRITICAL 3/4 TOP ROOF PLANE (11px deep: y=6..17, x=24..71)!
    # Angled parallelogram roof plane so we clearly see the entire top surface + luggage rack!
    for y in range(6, 18):
        dy = y - 6  # 0..11
        # West front edge shifts right slightly from north (x=24) to south (x=28) for 3/4 angle!
        lx = 24 + (dy // 3)
        rx = 69 + (dy // 4)
        for x in range(lx, rx + 1):
            if y == 6 or x == lx:
                cv.set(x, y, C("kawara", 0))
            elif y == 17:
                # Crisp eave drip molding separating 2D roof plane from vertical side wall!
                cv.set(x, y, C("kawara", 5 if x < 60 else 4))
            elif y == 16:
                cv.set(x, y, C("kawara", 1))
            elif x == rx:
                cv.set(x, y, C("kuro", 0))
            else:
                # Crowned 3/4 lacquered slate coach roof plane with NW specular sheen
                if 8 <= y <= 10 and lx + 3 <= x <= rx - 8:
                    cv.set(x, y, C("kawara", 4 if y == 9 else 3))
                elif y <= 12:
                    cv.set(x, y, C("kawara", 3 if (x + y) % 5 != 0 else 2))
                else:
                    cv.set(x, y, C("kawara", 2))

    # 3/4 Wrought-iron & brass roof luggage rail (BOTH north rail y=5 AND south rail y=14 visible!)
    cv.hline(27, 67, 5, C("cha", 4))
    for rx_post in range(28, 68, 6):
        cv.set(rx_post, 6, C("cha", 3))
    # Strapped leather travel trunk sitting ON the 3/4 roof plane (x=48..61, y=7..13)
    for y in range(7, 14):
        for x in range(48, 62):
            if x in (48, 61) or y in (7, 13):
                cv.set(x, y, C("darkwood", 1))
            elif x in (51, 58):
                # Brass-buckled leather straps across trunk top & front!
                cv.set(x, y, C("yellow", 3) if y == 10 else C("cha", 5))
            elif y <= 10:
                # Top plane of trunk!
                cv.set(x, y, C("wood", 5 if x < 58 else 4))
            else:
                # South face of trunk!
                cv.set(x, y, C("wood", 3))
    # Near (south) brass luggage rail IN FRONT of the trunk (y=14..15) — proves 3/4 depth!
    cv.hline(29, 69, 14, C("yellow", 3))
    for rx_post in range(30, 70, 6):
        cv.set(rx_post, 15, C("cha", 3))

    # 6. Glowing warm brass carriage lamp on front corner pillar (x=25..29, y=16..24) + rear lamp
    cv.hline(26, 28, 16, C("cha", 5))
    cv.hline(25, 29, 17, C("kuro", 1))
    for ly in range(18, 23):
        cv.set(25, ly, C("cha", 3))
        cv.set(29, ly, C("kuro", 1))
        for lx in range(26, 29):
            if lx == 27 and ly in (19, 20):
                cv.set(lx, ly, C("yellow", 5))
            else:
                cv.set(lx, ly, C("orange", 4 if ly < 21 else 3))
    cv.hline(26, 28, 23, C("cha", 3))
    cv.set(27, 24, C("kuro", 1))

    # Smaller rear brass lantern at x=72..75, y=20..25
    cv.hline(72, 74, 20, C("kuro", 1))
    for ly in range(21, 24):
        cv.set(72, ly, C("cha", 3))
        cv.set(73, ly, C("orange", 4 if ly == 22 else 3))
        cv.set(74, ly, C("kuro", 1))
    cv.hline(72, 74, 24, C("cha", 3))

    # 7. Near-side (south) front & rear spoked wheels + tiny grounded contact patches ONLY
    # Contact patches strictly under wheel tires (4-6px wide, ZERO pancake bar!)
    cv.hline(21, 26, 44, C("tarmac", 0))
    cv.hline(59, 66, 44, C("tarmac", 0))
    _draw_spoked_wheel(cv, cx=23.5, cy=37.5, rx=6.0, ry=6.3, shaded=False)
    _draw_spoked_wheel(cv, cx=62.5, cy=36.0, rx=7.5, ry=8.0, shaded=False)

    return cv


HOUSE_SPECS = {
    "crimson": {
        "pri": ("brick", [1, 2, 3, 4, 5]),       # muted burgundy/terracotta
        "sec": ("yellow", [0, 1, 2, 3, 4]),      # aged gold
        "trim": ("cha", 4),
        "emblem": "lion",
    },
    "emerald": {
        "pri": ("midori", [1, 2, 3, 4, 5]),      # deep forest/moss-emerald
        "sec": ("steel", [2, 3, 4, 5, 6]),       # muted medieval silver
        "trim": ("steel", 5),
        "emblem": "serpent",
    },
    "cobalt": {
        "pri": ("tile", [1, 2, 3, 4, 5]),        # deep slate-blue
        "sec": ("cha", [2, 3, 4, 5, 6]),         # tarnished bronze
        "trim": ("yellow", 2),
        "emblem": "eagle",
    },
    "amber": {
        "pri": ("yellow", [0, 1, 2, 3, 4]),      # warm ochre/aged gold
        "sec": ("tarmac", [0, 1, 2, 3, 4]),      # dark charcoal-brown
        "trim": ("cha", 4),
        "emblem": "badger",
    },
}


def _draw_house_emblem(cv: Canvas, ox: int, oy: int, house: str) -> None:
    """12x15 carved medieval house escutcheon shield at (ox, oy)."""
    spec = HOUSE_SPECS[house]
    pri_r, pri_i = spec["pri"]
    sec_r, sec_i = spec["sec"]

    # Shield silhouette & border (12w x 15h: x=0..11, y=0..14)
    for ry in range(15):
        hw = 6 if ry < 9 else max(1, 6 - (ry - 8))
        lx, rx = 6 - hw, 5 + hw
        for bx in range(lx, rx + 1):
            is_border = (bx in (lx, rx)) or (ry == 0) or (ry >= 13)
            if is_border:
                cv.set(ox + bx, oy + ry, C(sec_r, sec_i[3 if bx < 6 else 1]))
            else:
                cv.set(ox + bx, oy + ry, C(pri_r, pri_i[2 if bx < 6 else 1]))

    # Crisp 8x9 pixel heraldic motif centered at ox+2..ox+9, oy+2..oy+10
    patterns = {
        "lion": [
            "..hhl...",
            ".hhhhh..",
            ".hhlhh..",
            "..hhh.l.",
            ".lhhhhl.",
            "..hhh...",
            ".lh.hl..",
            ".l...l..",
        ],
        "serpent": [
            "..hhhl..",
            ".hl..hl.",
            "..hhh...",
            "....hhl.",
            "..hhhl..",
            ".hl.....",
            "..hhhl..",
            "...ll...",
        ],
        "eagle": [
            "h..hh..l",
            "hh.hh.ll",
            ".hhhhhl.",
            "..hhhh..",
            "..hhlh..",
            "...hh...",
            "..h..l..",
            "........",
        ],
        "badger": [
            "..llll..",
            ".lhWWll.",
            ".lhWWll.",
            "..lWWl..",
            ".llllll.",
            ".lhhhhll",
            "..l..l..",
            "........",
        ],
    }
    pat = patterns[spec["emblem"]]
    for py, row in enumerate(pat):
        for px, ch in enumerate(row):
            if ch == ".":
                continue
            if ch == "W":
                col = C("cream", 5)
            elif ch == "h":
                col = C(sec_r, sec_i[4])
            else:
                col = C(sec_r, sec_i[2])
            cv.set(ox + 2 + px, oy + 2 + py, col)


def build_quidditch_tower(house: str) -> Canvas:
    """48x96 (3x6 tiles): Shared 3/4 Quidditch spectator stand with house cloth & stone plinth."""
    cv = Canvas(48, 96)
    spec = HOUSE_SPECS[house]
    pri_r, pri_i = spec["pri"]
    sec_r, sec_i = spec["sec"]

    # 1. y=1..9: Brass/oak finial mast & fluttering swallowtail house pennant
    cv.vline(23, 1, 9, C("yellow", 3))
    cv.vline(24, 1, 9, C("cha", 3))
    cv.hline(22, 25, 8, C("yellow", 3))
    # Swallowtail pennant (x=25..39, y=2..6)
    for py in range(2, 7):
        end_x = 39 if py in (2, 6) else (36 if py == 4 else 38)
        for px in range(25, end_x + 1):
            wave_y = py + (1 if (px >= 31 and px <= 35) else 0)
            if py in (2, 6):
                col = C(sec_r, sec_i[3])
            else:
                col = C(pri_r, pri_i[3 if px < 32 else 2])
            cv.set(px, wave_y, col)

    # 2. y=9..28: 3/4 Octagonal Conical Striped Canopy (clearly showing sloped 3/4 roof planes!)
    # Notice: 3/4 foreshortened eave drops to y=26 at center (x=16..31) and rises to y=22 at outer wings (x=4, 43)!
    apex_x, apex_y = 23.5, 9.0
    for y in range(9, 29):
        t = (y - apex_y) / 15.0  # reaches full width 20px at y=24
        half_w = min(20.5, 1.5 + t * 19.0)
        lx = int(round(apex_x - half_w))
        rx = int(round(apex_x + half_w))
        for x in range(lx, rx + 1):
            # Octagonal 3/4 front eave curve: outer facets terminate higher (y=23..25), center at y=27
            dx_norm = abs(x - apex_x) / 20.5
            eave_y = int(round(27.0 - 4.2 * (dx_norm ** 1.4)))
            valance_y = eave_y + 1
            if y > valance_y:
                continue

            # Determine angular sector from apex -> 7 visible stripes across the 5 octagonal roof planes!
            ang = math.atan2(y - apex_y + 0.5, x - apex_x)  # ~0.35 .. 2.79 rad
            sector = int((ang - 0.25) / 0.37)  # 0..6
            is_pri = (sector % 2 == 0)
            ramp, idxs = (pri_r, pri_i) if is_pri else (sec_r, sec_i)

            # 3/4 NW-to-SE lighting across conical facets (west facets sunlit, east facets shaded!)
            if x < apex_x - 8:
                shade = 4
            elif x < apex_x - 1:
                shade = 3
            elif x <= apex_x + 4:
                shade = 2
            elif x <= apex_x + 11:
                shade = 1
            else:
                shade = 0

            if x in (lx, rx) or y == 9:
                col = C("darkwood", 1)
            elif y == eave_y:
                # Horizontal gold/silver braid along the 3/4 octagonal canopy rim!
                col = C(sec_r, sec_i[min(4, shade + 1)])
            elif y == valance_y:
                # Scalloped hanging valance fringe
                if (x % 3) == 0:
                    continue
                col = C(pri_r, pri_i[max(0, shade - 1)])
            else:
                # Subtle horizontal fabric seam rings at y=15, 20 showing 3/4 cone curvature
                if y in (15, 20) and (x + y) % 2 == 0:
                    col = C(ramp, idxs[max(0, shade - 1)])
                else:
                    col = C(ramp, idxs[shade])
            cv.set(x, y, col)

    # 3. y=28..48: Open 3/4 Timber Viewing Gallery Box (aged oak posts, tiered interior benches & 3/4 rail)
    # Side facets x=8..15 and x=32..39 step upward by 2px toward outer corners!
    for y in range(25, 49):
        for x in range(8, 40):
            # Don't overwrite canopy overhang above eave
            if cv.get(x, y)[3] == 255:
                continue
            step_up = 2 if (x < 12 or x > 35) else (1 if (x < 16 or x > 31) else 0)
            wy = y + step_up
            if wy < 28:
                continue
            if wy <= 40:
                # Deep shaded viewing box interior + 2 tiered oak spectator bench rails
                if wy in (33, 37) and 11 <= x <= 36:
                    cv.set(x, y, C("wood", 4 if x < 26 else 3))
                elif wy in (34, 38) and 11 <= x <= 36:
                    cv.set(x, y, C("darkwood", 2))
                else:
                    cv.set(x, y, C("ink", 0 if wy < 32 else 1))
            elif wy in (41, 42):
                # 3/4 Top wooden handrail plane of gallery!
                cv.set(x, y, C("cedar", 5 if wy == 41 and x < 30 else 4))
            elif wy <= 46:
                # Timber gallery parapet paneling
                cv.set(x, y, C("wood", 4 if x < 16 else (3 if x <= 31 else 2)))
            elif wy == 47:
                # Molded timber floor cornice
                cv.set(x, y, C("darkwood", 1))

    # Vertical octagonal oak gallery & tower posts (continuous structural timber columns!)
    for px0, px1, shade_idx in [(7, 9, 4), (15, 17, 5), (30, 32, 3), (38, 40, 2)]:
        top_post_y = 24 if px0 in (7, 38) else 27
        for y in range(top_post_y, 88):
            if y < 29 and cv.get(px0 + 1, y)[3] == 255:
                continue
            cv.set(px0, y, C("darkwood", 1 if px0 == 7 else 2))
            cv.set(px0 + 1, y, C("wood", shade_idx))
            cv.set(px1, y, C("darkwood", 1))

    # 4. y=48..86: Tall 3/4 Octagonal Timber-Framed Tower wrapped in draped medieval house cloth
    for y in range(47, 87):
        for x in range(9, 39):
            if x in (15, 16, 17, 30, 31, 32):
                continue  # preserve front oak posts
            step_up = 2 if (x < 12 or x > 35) else (1 if (x < 15 or x > 32) else 0)
            ly = y + step_up
            if ly < 48:
                continue

            if ly in (48, 49):
                # Diagonal house ribbon trim under gallery cornice
                use_sec = ((x + ly) // 2) % 2 == 0
                r_name, r_idx = (sec_r, sec_i[3]) if use_sec else (pri_r, pri_i[2])
                cv.set(x, y, C(r_name, r_idx))
            elif ly == 50:
                cv.set(x, y, C("darkwood", 1))
            elif ly <= 75:
                # Heavy vertical pleated house cloth hangings on SW (10..14), S (18..29), SE (33..37)
                if x < 15:
                    # SW sunlit angled facet: secondary stripe + primary border
                    is_stripe = x in (11, 12)
                    r_name, r_arr = (sec_r, sec_i) if is_stripe else (pri_r, pri_i)
                    cv.set(x, y, C(r_name, r_arr[4 if (ly % 6 != 0) else 3]))
                elif x <= 29:
                    # Front center facet: rich pleated primary banner flanked by secondary vertical borders
                    if x in (18, 19, 28, 29):
                        cv.set(x, y, C(sec_r, sec_i[3 if x < 24 else 2]))
                    else:
                        pleat = 3 if (x in (21, 22, 25)) else 2
                        if x >= 26:
                            pleat = 1
                        cv.set(x, y, C(pri_r, pri_i[pleat]))
                else:
                    # SE shaded angled facet
                    is_stripe = x in (35, 36)
                    r_name, r_arr = (sec_r, sec_i) if is_stripe else (pri_r, pri_i)
                    cv.set(x, y, C(r_name, r_arr[1 if (ly % 6 != 0) else 0]))
            elif ly == 76:
                # Lower timber girt beam with brass studs
                cv.set(x, y, C("yellow", 3) if (x % 4 == 0) else C("wood", 4 if x < 28 else 3))
            else:
                # y=77..86: Exposed X-braced dark oak timber framing above stone plinth!
                rel_y = ly - 77  # 0..9
                in_sw = (10 <= x <= 14)
                in_s = (18 <= x <= 29)
                in_se = (33 <= x <= 37)
                brace = False
                if in_s:
                    bx = (x - 18) % 6  # two 6px X-brace bays across front
                    if abs(bx - (rel_y * 5) // 9) <= 0 or abs((5 - bx) - (rel_y * 5) // 9) <= 0:
                        brace = True
                elif in_sw:
                    bx = x - 10
                    if abs(bx - (rel_y * 4) // 9) == 0 or abs((4 - bx) - (rel_y * 4) // 9) == 0:
                        brace = True
                elif in_se:
                    bx = x - 33
                    if abs(bx - (rel_y * 4) // 9) == 0 or abs((4 - bx) - (rel_y * 4) // 9) == 0:
                        brace = True

                if brace:
                    cv.set(x, y, C("wood", 4 if x < 28 else 3))
                else:
                    cv.set(x, y, C("darkwood", 1 if x < 28 else 0))

    # Central House Emblem Shield on front banner (x=18..29, y=54..68)
    _draw_house_emblem(cv, 18, 54, house)

    # 5. y=84..95: Grounded 3/4 Octagonal Limestone Plinth Base (ZERO black oval pancake!)
    # Outer octagonal corners (x=5..13 and x=34..42) step up naturally from y=95 center to y=92 outer edges!
    for x in range(5, 43):
        if x < 14:
            step = (14 - x + 1) // 3  # 1..3px upward octagonal bevel on left
            facet_tone = 1
        elif x <= 33:
            step = 0
            facet_tone = 0
        else:
            step = (x - 33 + 1) // 3  # 1..3px upward octagonal bevel on right
            facet_tone = -1

        top_y = 86 - step
        bot_y = 95 - step

        if x in (5, 42):
            for y in range(top_y + 1, bot_y + 1):
                cv.set(x, y, C("pavement", 1 if x == 5 else 0))
            continue

        # 3px-deep sloped 3/4 stone water-table top ledge!
        cv.set(x, top_y, C("pavement", 2))
        cv.set(x, top_y + 1, C("stone", 6 if facet_tone >= 0 else 4))
        cv.set(x, top_y + 2, C("stone", 5 if facet_tone >= 0 else 3))

        # 2 courses of weathered Scottish limestone plinth blocks + moss at ground line
        for y in range(top_y + 3, bot_y):
            h = hash2d(x, y, 811)
            if y == top_y + 3:
                cv.set(x, y, C("pavement", 1))
            elif y >= bot_y - 2 and (h % 4 == 0):
                cv.set(x, y, C("moss", 2 if facet_tone >= 0 else 1))
            else:
                cv.set(x, y, ashlar_stone_color(x, y, course_h=3, block_w=6, tone_shift=facet_tone, wrap_w=48))
        # Crisp octagonal stone ground contact edge (NO black blob!)
        cv.set(x, bot_y, C("pavement", 0))

    return cv


def _draw_single_goalpost(cv: Canvas, cx: int, hoop_cy: int, plinth_cy: int) -> None:
    """Single 3/4 brass Quidditch goalpost mounted on a carved 3/4 octagonal stone plinth."""
    # 1. Carved 3/4 octagonal stone plinth (NO fake grass inside, NO black oval shadow!)
    rx_top, ry_top = 10.5, 4.5
    wall_h = 6
    for y in range(int(plinth_cy - ry_top - 1), int(plinth_cy + ry_top + wall_h + 2)):
        for x in range(cx - 12, cx + 13):
            dx = abs(x - cx) / rx_top
            dy_top = abs(y - plinth_cy) / ry_top
            d_top = max(dx, dy_top, (dx + dy_top) * 0.73)

            if d_top <= 1.0:
                # Visible 2D flat octagonal limestone top surface!
                if d_top > 0.86:
                    cv.set(x, y, C("pavement", 1 if y < plinth_cy else 2))
                else:
                    joint = ((x + y) % 6 == 0)
                    cv.set(x, y, C("pavement", 4) if joint else C("stone", 6 if x <= cx else 5))
            else:
                # Vertical stone plinth facets below top plane
                in_wall = False
                for extr in range(1, wall_h + 1):
                    dy_e = abs((y - extr) - plinth_cy) / ry_top
                    if max(dx, dy_e, (dx + dy_e) * 0.73) <= 1.0:
                        in_wall = True
                        break
                if in_wall and y > plinth_cy:
                    dy_bot = abs((y - wall_h) - plinth_cy) / ry_top
                    d_bot = max(dx, dy_bot, (dx + dy_bot) * 0.73)
                    if d_bot > 0.90 or abs(x - cx) >= 10:
                        cv.set(x, y, C("pavement", 0))
                    elif (x + y) % 5 == 0 and y >= plinth_cy + wall_h - 1:
                        cv.set(x, y, C("moss", 1))
                    elif y % 3 == 0:
                        cv.set(x, y, C("flagstone", 1))
                    else:
                        cv.set(x, y, C("flagstone", 3 if x < cx else 2))

    # Molded bronze pole socket collar on stone top plane
    for dy, hw in [(-1, 2), (0, 3), (1, 3), (2, 2)]:
        py = plinth_cy + dy
        for dx in range(-hw, hw + 1):
            col = C("yellow", 3) if dx < 0 else (C("cha", 4) if dx == 0 else C("cha", 2))
            if abs(dx) == hw:
                col = C("darkwood", 1)
            cv.set(cx + dx, py, col)

    # 2. Vertical turned brass post from socket up to hoop bracket
    pole_top = hoop_cy + 9
    pole_bot = plinth_cy - 1
    for y in range(pole_top, pole_bot + 1):
        is_collar = ((y - pole_top) % 9 == 4)
        if is_collar:
            cv.set(cx - 2, y, C("darkwood", 2))
            cv.set(cx - 1, y, C("yellow", 4))
            cv.set(cx, y, C("yellow", 3))
            cv.set(cx + 1, y, C("cha", 3))
            cv.set(cx + 2, y, C("darkwood", 1))
        else:
            cv.set(cx - 1, y, C("yellow", 4 if (y % 4 != 0) else 3))
            cv.set(cx, y, C("cha", 4))
            cv.set(cx + 1, y, C("darkwood", 2))

    # Ornate curved brass U-bracket cradling bottom of hoop (hoop_cy+8 .. hoop_cy+10)
    cv.hline(cx - 3, cx + 3, hoop_cy + 9, C("yellow", 3))
    cv.hline(cx - 2, cx + 2, hoop_cy + 10, C("cha", 3))

    # 3. 3/4 Perspective Brass Ring (foreshortened rx=7.5, ry=9.0 + 2px side barrel depth!)
    # Draw shaded 3/4 barrel extrusion at (cx + 1.6, hoop_cy + 0.4) first, then sunlit front face at (cx - 0.5, hoop_cy)!
    rx_out, ry_out = 7.6, 8.8
    rx_in, ry_in = 4.7, 5.9
    for y in range(hoop_cy - 10, hoop_cy + 11):
        for x in range(cx - 10, cx + 11):
            # Front ring metric
            df_out = math.hypot((x - (cx - 0.5)) / rx_out, (y - hoop_cy) / ry_out)
            df_in = math.hypot((x - (cx - 0.5)) / rx_in, (y - hoop_cy) / ry_in)
            # Back/barrel ring metric shifted +1.8px right for 3/4 ring thickness!
            db_out = math.hypot((x - (cx + 1.3)) / rx_out, (y - (hoop_cy + 0.3)) / ry_out)
            db_in = math.hypot((x - (cx + 1.3)) / rx_in, (y - (hoop_cy + 0.3)) / ry_in)

            in_front = (df_out <= 1.0 and df_in >= 1.0)
            in_barrel = (db_out <= 1.0 and db_in >= 1.0)

            if in_front:
                if df_out > 0.90:
                    cv.set(x, y, C("cha", 3) if (x < cx and y < hoop_cy) else C("darkwood", 1))
                elif df_in < 1.12:
                    cv.set(x, y, C("cha", 3) if x > cx else C("yellow", 2))
                else:
                    # Metallic brass specular gradient (NW bright gold -> SE tarnished bronze)
                    if x <= cx and y <= hoop_cy:
                        cv.set(x, y, C("yellow", 4 if (x + y) % 3 else 5))
                    elif x <= cx or y <= hoop_cy - 3:
                        cv.set(x, y, C("yellow", 3))
                    else:
                        cv.set(x, y, C("cha", 4 if y < hoop_cy + 4 else 3))
            elif in_barrel:
                # 3/4 metallic inner/outer cylinder depth of the brass hoop!
                if db_out > 0.88 or db_in < 1.14:
                    cv.set(x, y, C("darkwood", 1))
                else:
                    cv.set(x, y, C("cha", 2 if y > hoop_cy else 3))


def build_goal_hoops() -> Canvas:
    """80x64 (5x4 tiles): Three staggered-height 3/4 brass Quidditch goalposts on stone plinths."""
    cv = Canvas(80, 64)
    # Slight 3/4 ground stagger: center post slightly back (plinth_cy=52, tallest hoop_cy=11),
    # left post (cx=14, hoop_cy=16, plinth_cy=55), right post (cx=66, hoop_cy=18, plinth_cy=55)
    _draw_single_goalpost(cv, cx=40, hoop_cy=11, plinth_cy=52)
    _draw_single_goalpost(cv, cx=14, hoop_cy=16, plinth_cy=55)
    _draw_single_goalpost(cv, cx=66, hoop_cy=18, plinth_cy=55)
    return cv


def build_magic_boat() -> Canvas:
    """32x48 (2x3 tiles): Grounded 3/4 clinker-built oak rowboat oriented N-S with bow lantern."""
    cv = Canvas(32, 48)

    # 1. Hull geometry y=7..45 (strictly symmetric integer half-width around cx=15.5 -> lx=16-hw, rx=15+hw)
    def hull_hw_int(y: int) -> int:
        if y < 7 or y > 45:
            return 0
        if y <= 25:
            t = (y - 7) / 18.0
            return max(1, min(10, int(round(1.4 + 8.6 * (math.sin(t * math.pi * 0.5) ** 0.80)))))
        elif y <= 34:
            return 10  # x=6..25 symmetric 20px beam
        else:
            t = (y - 34) / 11.0
            return max(5, int(round(10.0 - 4.4 * (t ** 1.15))))

    # Draw exterior clinker hull sides & interior planked floor
    for y in range(7, 46):
        hw = hull_hw_int(y)
        lx = 16 - hw
        rx = 15 + hw

        # Gunwale rim curves slightly down in 3/4, revealing exterior hull strakes at stern!
        inner_hw = max(0, hw - (2 if y < 36 else 3))
        ilx = 16 - inner_hw
        irx = 15 + inner_hw

        for x in range(lx, rx + 1):
            # Subtle damp waterline shading at hull bottom (y=43..45) & extreme outer hull curve
            if y == 45:
                cv.set(x, y, C("kawara", 0))
            elif y == 44:
                cv.set(x, y, C("kawara", 1) if (lx < x < rx) else C("kawara", 0))
            elif y >= 41:
                # Sloped oak transom stern exterior face!
                if x in (lx, rx):
                    cv.set(x, y, C("darkwood", 1))
                elif y == 41:
                    # Top wooden stern rail!
                    cv.set(x, y, C("cedar", 5 if x < 16 else 4))
                else:
                    cv.set(x, y, C("wood", 4 if (x < 16 and y == 42) else (3 if x < 18 else 2)))
            elif x == lx or x == rx:
                # Outer clinker hull outline + lower hull strake shadow
                cv.set(x, y, C("darkwood", 1 if x == lx else 0))
            elif x == lx + 1:
                # Sunlit port (west) oak gunwale top plane!
                cv.set(x, y, C("cedar", 5 if y < 34 else 4))
            elif x == rx - 1:
                # Starboard (east) oak gunwale top plane + exterior strake!
                cv.set(x, y, C("wood", 5 if y < 22 else 4))
            elif x < ilx:
                cv.set(x, y, C("cedar", 4))
            elif x > irx:
                cv.set(x, y, C("wood", 3))
            else:
                # Interior boat cavity!
                if y <= 14:
                    # Triangular forward bow deck cap
                    cv.set(x, y, C("wood", 5 if x <= 15 else 4))
                elif y == 15:
                    cv.set(x, y, C("darkwood", 1))  # shadow under bow deck
                elif y >= 38:
                    # Stern bench seat
                    cv.set(x, y, C("wood", 4 if y == 38 else 3))
                else:
                    # Planked N-S oak interior floorboards + central keelson & horizontal hull ribs!
                    is_keelson = x in (15, 16)
                    is_rib = (y in (19, 27, 35))
                    plank_seam = ((x - 8) % 3 == 0)
                    if is_keelson:
                        cv.set(x, y, C("wood", 3 if x == 15 else 2))
                    elif is_rib:
                        cv.set(x, y, C("wood", 3 if x < 16 else 2))
                    elif plank_seam:
                        cv.set(x, y, C("darkwood", 1))
                    else:
                        cv.set(x, y, C("darkwood", 3 if x < 16 else 2))

    # 2. Two crisp horizontal oak bench thwarts spanning midships (y=21..23 and y=30..32)
    for ty in (21, 30):
        hw = hull_hw_int(ty) - 1
        blx, brx = 16 - hw, 15 + hw
        for x in range(blx, brx + 1):
            # Top 2px = sunlit flat wooden bench plane, 3rd px = front edge, 4th px = cast shadow on hull floor!
            cv.set(x, ty, C("cedar", 5 if x < 18 else 4))
            cv.set(x, ty + 1, C("wood", 5 if x < 18 else 4))
            cv.set(x, ty + 2, C("darkwood", 2))
            if blx + 1 <= x <= brx - 1:
                cv.set(x, ty + 3, C("darkwood", 0))
        # Iron bench knees securing thwarts to gunwales
        cv.set(blx, ty + 1, C("cha", 3))
        cv.set(brx, ty + 1, C("cha", 2))

    # Brass oarlocks on port & starboard gunwales at y=25
    cv.set(6, 25, C("yellow", 3))
    cv.set(25, 25, C("cha", 4))

    # 3. Wrought-iron swan-neck bow post & glowing warm amber magic lantern (y=2..12)
    # Iron stem rises from bow peak (15..16, y=7..9) up to y=2 and arches forward/left to hang lantern at x=10..14
    cv.vline(15, 3, 9, C("kuro", 1))
    cv.vline(16, 4, 9, C("steel", 2))
    cv.hline(12, 15, 2, C("kuro", 1))
    cv.hline(12, 15, 3, C("cha", 3))
    cv.set(12, 4, C("kuro", 1))

    # Hanging warm amber brass/iron lantern (x=10..14, y=5..11 — connected solidly to iron neck!)
    cv.hline(10, 14, 5, C("kuro", 1))
    for ly in range(6, 10):
        cv.set(10, ly, C("kuro", 2))
        cv.set(14, ly, C("kuro", 1))
        for lx in range(11, 14):
            if lx == 12 and ly in (7, 8):
                cv.set(lx, ly, C("yellow", 5))
            else:
                cv.set(lx, ly, C("orange", 4 if ly < 9 else 3))
    cv.hline(10, 14, 10, C("kuro", 1))
    cv.set(12, 11, C("cha", 4))

    # Warm amber lantern glint on bow gunwale below lantern
    cv.set(13, 10, C("yellow", 3))
    cv.set(14, 9, C("cha", 5))

    return cv


def build_all_props_and_quidditch() -> list[str]:
    saved = []
    p_carriage = build_thestral_carriage().save("wz-v2-prop-thestral-carriage.png")
    saved.append(str(p_carriage))

    for house in ("crimson", "emerald", "cobalt", "amber"):
        p_t = build_quidditch_tower(house).save(f"wz-v2-qd-tower-{house}.png")
        saved.append(str(p_t))

    p_hoops = build_goal_hoops().save("wz-v2-qd-goal-hoops.png")
    saved.append(str(p_hoops))

    p_boat = build_magic_boat().save("wz-v2-prop-magic-boat.png")
    saved.append(str(p_boat))
    return saved


if __name__ == "__main__":
    for p in build_all_props_and_quidditch():
        print("Built:", p)
