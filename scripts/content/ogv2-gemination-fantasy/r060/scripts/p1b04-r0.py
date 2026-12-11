import math
import os
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def ellipse_metric(px, py, cx, cy, rx, ry, angle_deg=0.0):
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    dx, dy = px - cx, py - cy
    lx = dx * ca + dy * sa
    ly = -dx * sa + dy * ca
    return (lx / rx) ** 2 + (ly / ry) ** 2, lx, ly


def apply_mask_with_outline(img, mask, color_fn, outline_col):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                img.putpixel((x, y), outline_col)
            else:
                img.putpixel((x, y), color_fn(x, y))


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: disallowed color {(r, g, b)} at ({x}, {y})")


def build_giants_overturned_goblet():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    brass = PAL["yellow"]
    sand = PAL["cream"]
    dark_cav = PAL["cha"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadows under raised foot touch-point, stem gap, and bowl
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            m_bowl, _, _ = ellipse_metric(px, py, 13.8, 24.7, 7.6, 2.9, -14.0)
            m_stem, _, _ = ellipse_metric(px, py, 20.6, 19.3, 4.2, 1.5, -24.0)
            m_foot, _, _ = ellipse_metric(px, py, 26.2, 15.6, 3.6, 1.8, -12.0)
            m = min(m_bowl, m_stem, m_foot)
            if m <= 1.0:
                if m <= 0.58:
                    put_px(img, x, y, ink[0])
                else:
                    put_px(img, x, y, pave[0])

    # Axis vectors: from back-right raised foot toward front-left bowl mouth
    ux, uy = -0.824, 0.567
    vx, vy = 0.567, 0.824

    # 2. Broad raised brass foot (tilted 3/4 oval disc with rolled rim)
    foot_mask = [[False] * w for _ in range(h)]
    foot_front = [[0.0] * w for _ in range(h)]
    fcx, fcy = 24.3, 9.1
    bcx, bcy = fcx - 1.3 * ux, fcy - 1.3 * uy
    r_maj, r_min = 6.9, 3.8
    ang_foot = math.degrees(math.atan2(vy, vx)) - 90.0

    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            mf, _, _ = ellipse_metric(px, py, fcx, fcy, r_min, r_maj, -ang_foot)
            mb, _, _ = ellipse_metric(px, py, bcx, bcy, r_min, r_maj, -ang_foot)
            if mf <= 1.0 or mb <= 1.0:
                foot_mask[y][x] = True
                foot_front[y][x] = mf

    def shade_foot(x, y):
        px, py = x + 0.5, y + 0.5
        s = (px - fcx) * vx + (py - fcy) * vy
        mf = foot_front[y][x]
        # Back-side rolled rim edge visible behind front plane
        if mf > 0.92:
            if s < -2.2:
                return brass[5]
            if s < 0.8:
                return brass[4]
            if s < 3.5:
                return brass[3]
            return brass[2]
        # Stepped inner pedestal face of the foot facing the stem
        if mf > 0.62:
            if s < -1.5:
                return brass[4]
            if s < 1.8:
                return brass[3]
            return brass[1]
        if mf > 0.34:
            # Concave inner ring catches light on lower-right inner bevel
            if s > 1.0:
                return brass[3]
            return brass[1]
        return brass[2] if s < 0.5 else brass[1]

    apply_mask_with_outline(img, foot_mask, shade_foot, brass[0])

    # 3. Stem with decorative central knop connecting foot to bowl
    stem_mask = [[False] * w for _ in range(h)]
    stem_coords = {}
    sx0, sy0 = 23.4, 9.7
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            d = (px - sx0) * ux + (py - sy0) * uy
            s = (px - sx0) * vx + (py - sy0) * vy
            if -0.8 <= d <= 6.8:
                # Profile with pedestal base, narrow stem, central knop at d=2.9, collar at d=5.2
                rad = 2.0
                if d < 1.3:
                    rad = 2.0 + 0.9 * (1.3 - max(0.0, d)) / 1.3
                knop = max(0.0, 1.0 - ((d - 2.9) / 1.45) ** 2)
                rad = max(rad, 1.9 + 1.25 * knop)
                collar = max(0.0, 1.0 - ((d - 5.1) / 0.9) ** 2)
                rad = max(rad, 1.9 + 0.55 * collar)
                if abs(s) <= rad:
                    stem_mask[y][x] = True
                    stem_coords[(x, y)] = (d, s / max(0.1, rad))

    def shade_stem(x, y):
        d, sn = stem_coords[(x, y)]
        is_knop_crest = abs(d - 2.9) < 0.75
        if sn < -0.52:
            return brass[5] if is_knop_crest else brass[4]
        if sn < -0.10:
            return brass[4] if is_knop_crest else brass[3]
        if sn < 0.38:
            return brass[3] if is_knop_crest else brass[2]
        return brass[1]

    apply_mask_with_outline(img, stem_mask, shade_stem, brass[0])

    # 4. Giant overturned brass bowl (3D chalice body + engraved rings + rolled rim)
    bx0, by0 = 18.2, 13.3
    bowl_len = 10.4
    bowl_mask = [[False] * w for _ in range(h)]
    bowl_info = {}

    def bowl_radius(d):
        if d < 3.2:
            t = max(0.0, d / 3.2)
            base_r = 2.1 + 4.55 * math.sin(t * math.pi * 0.5)
        else:
            t = (d - 3.2) / (bowl_len - 3.2)
            base_r = 6.65 - 0.25 * math.sin(t * math.pi) + 0.55 * (t ** 2)
        # Decorative raised circumferential bands
        ring1 = 0.42 * max(0.0, 1.0 - ((d - 4.0) / 0.65) ** 2)
        ring2 = 0.40 * max(0.0, 1.0 - ((d - 7.7) / 0.65) ** 2)
        return base_r + ring1 + ring2

    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            best_m = 999.0
            best_d = 0.0
            best_sn = 0.0
            # Sweep cross-sectional 3/4 ellipses along chalice axis
            for step in range(45):
                d = (step / 44.0) * bowl_len
                cx = bx0 + d * ux
                cy = by0 + d * uy
                rmaj = bowl_radius(d)
                rmin = rmaj * 0.55
                du = (px - cx) * ux + (py - cy) * uy
                dv = (px - cx) * vx + (py - cy) * vy
                m = (du / rmin) ** 2 + (dv / rmaj) ** 2
                if m < best_m:
                    best_m = m
                    best_d = d
                    best_sn = dv / rmaj
            if best_m <= 1.0:
                bowl_mask[y][x] = True
                bowl_info[(x, y)] = (best_d, best_sn)

    mcx = bx0 + bowl_len * ux
    mcy = by0 + bowl_len * uy

    def shade_bowl(x, y):
        px, py = x + 0.5, y + 0.5
        d, sn = bowl_info[(x, y)]
        # Decorative engraved band accents
        on_ring_hi = (3.45 <= d <= 4.15) or (7.15 <= d <= 7.85)
        on_ring_lo = (4.15 < d <= 4.75) or (7.85 < d <= 8.45)

        if sn < -0.62:
            col = 4
        elif sn < -0.26:
            col = 5 if not on_ring_lo else 4
        elif sn < 0.14:
            col = 4 if not on_ring_lo else 3
        elif sn < 0.52:
            col = 3 if not on_ring_lo else 2
        elif sn < 0.80:
            col = 1
        else:
            # Subtle ground bounce-light near lower silhouette
            col = 2
        if on_ring_hi and col < 5 and sn < 0.35:
            col += 1
        # Slight rounding shadow near rear base of bowl
        if d < 1.1 and col > 2 and sn > -0.1:
            col -= 1
        return brass[col]

    apply_mask_with_outline(img, bowl_mask, shade_bowl, brass[0])

    # 5. Rolled mouth rim and dark oval mouth cavity facing front-left
    rmaj_out, rmin_out = 7.35, 4.15
    rmaj_in, rmin_in = 5.55, 2.85
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            du = (px - mcx) * ux + (py - mcy) * uy
            dv = (px - mcx) * vx + (py - mcy) * vy
            mo = (du / rmin_out) ** 2 + (dv / rmaj_out) ** 2
            mi = (du / rmin_in) ** 2 + (dv / rmaj_in) ** 2
            if mo <= 1.0:
                sn = dv / rmaj_out
                if mo > 0.78:
                    put_px(img, x, y, brass[0])
                elif mi > 1.0:
                    # Thick rolled brass lip
                    if mi < 1.24:
                        put_px(img, x, y, brass[0] if sn < 0.2 else brass[2])
                    elif sn < -0.35:
                        put_px(img, x, y, brass[5])
                    elif sn < 0.15:
                        put_px(img, x, y, brass[4])
                    elif sn < 0.60:
                        put_px(img, x, y, brass[3])
                    else:
                        put_px(img, x, y, brass[2])
                else:
                    # Deep hollow interior of overturned goblet
                    in_s = dv / rmaj_in
                    in_u = du / rmin_in
                    if in_s < -0.15 or (in_u < -0.15 and in_s < 0.35):
                        put_px(img, x, y, dark_cav[0])
                    elif in_s < 0.42:
                        put_px(img, x, y, dark_cav[1])
                    elif in_s < 0.76:
                        put_px(img, x, y, brass[0])
                    else:
                        put_px(img, x, y, brass[1])

    # 6. Drift of pale cave sand spilling out of the dark oval mouth onto floor
    sand_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            du = (px - mcx) * ux + (py - mcy) * uy
            dv = (px - mcx) * vx + (py - mcy) * vy
            mi = (du / rmin_in) ** 2 + (dv / rmaj_in) ** 2
            # Sand inside lower half of oval mouth
            in_mouth_sand = (mi <= 0.96) and (dv > 0.4 + 0.35 * abs(du))
            # Pouring tongue crossing the lower brass lip
            m_pour, _, _ = ellipse_metric(px, py, 8.2, 23.6, 3.6, 2.7, -18.0)
            # Broad drift fanning out on the cave floor
            m_fan, _, _ = ellipse_metric(px, py, 8.0, 26.5, 6.5, 3.0, 6.0)
            m_left, _, _ = ellipse_metric(px, py, 3.8, 26.2, 2.6, 2.0, -10.0)
            m_right, _, _ = ellipse_metric(px, py, 12.6, 27.6, 3.2, 1.9, 12.0)
            if in_mouth_sand or min(m_pour, m_fan, m_left, m_right) <= 1.0:
                sand_mask[y][x] = True

    rng = random.Random(4201)
    grain_noise = [[rng.randint(-1, 1) for _ in range(w)] for _ in range(h)]

    def shade_sand(x, y):
        px, py = x + 0.5, y + 0.5
        du = (px - mcx) * ux + (py - mcy) * uy
        dv = (px - mcx) * vx + (py - mcy) * vy
        mi = (du / rmin_in) ** 2 + (dv / rmaj_in) ** 2
        # Tucked inside dark goblet throat
        if mi < 0.85 and py < 22.8:
            return sand[2] if px > 9.5 else sand[3]
        # Top-left lit dune crest spilling from lip
        light = (10.5 - px) * 0.22 + (25.8 - py) * 0.38
        ridge = max(0.0, 1.3 - abs((px - 7.5) + (py - 24.5) * 0.6) * 0.35)
        val = 3.6 + light + ridge * 0.9 + grain_noise[y][x] * 0.35
        idx = max(1, min(6, int(round(val))))
        if py >= 28.2 and idx > 3:
            idx = 3
        return sand[idx]

    apply_mask_with_outline(img, sand_mask, shade_sand, sand[0])

    # Small spilled 2x2 sand clump at front-left toe
    for sx, sy, sc in ((1, 25, 0), (2, 25, 0), (1, 26, 0), (2, 24, 0), (2, 26, 0), (3, 25, 5)):
        if img.getpixel((sx, sy))[3] == 0:
            put_px(img, sx, sy, sand[sc])
    put_px(img, 2, 25, sand[5])

    return img


def build_salt_rimmed_gauntlet():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    st = PAL["steel"]
    wh = PAL["white"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Explicit 32x16 pixel map for crisp 1x readability:
    # Legend:
    # '.' = transparent
    # 'k','a' = contact shadow (ink[0], asphalt[0])
    # '0'..'6' = iron gauntlet ramp (steel[0..6])
    # 'A'..'G' = white salt crust ramp (white[0..6])
    rows = [
        "................................",  # y=0
        "....................000AE0......",  # y=1  flared rear cuff top + salt rim
        "........0000000....0565GFG0.....",  # y=2  top plane back edge + raised cuff
        "......00456543200.04554AGFG0....",  # y=3  broad metacarpal top plane + wrist + cuff
        ".....045655544322045432A0GFGA...",  # y=4  dorsal ridge & rivets + tilted cuff
        "....045565544332104332100EFGFA..",  # y=5  top plane + wrist overlap + salt rim
        "...00232111111121032210AEFFGFGA.",  # y=6  knuckle crease + lifted cuff on salt
        "..05405656565654202110AEGGFFGFA.",  # y=7  thumb + front transverse knuckle ridge + thick salt shelf
        "..0320210210210210000AEFGFEEFDA.",  # y=8  overlapping knuckle shadow + salt crust lifting cuff
        "..0530540540540530aaAEFFGFEEDCA.",  # y=9  overlapping finger lame 1 + gap shadow + thick salt
        "..0320210210210210kaAEFEDEDDCBA.",  # y=10 overlapping finger shadow + lifted wrist gap + salt
        "..0420530540530420kkADEDCCDCBBA.",  # y=11 overlapping finger lame 2 + salt crystal facets
        "...00031032031000akkaACDCCBBBAA.",  # y=12 fingertips + contact shadow + salt base
        "....aa000000000aakkkkaAAAAAAAaa.",  # y=13 knuckle contact shadow + salt crust bottom outline
        ".....aaaaaaaaaaa..aaaaaaaaaaaa..",  # y=14 soft opaque floor shadow
        "................................",  # y=15
    ]

    cmap = {
        ".": None,
        "k": ink[0],
        "a": asp[0],
        "0": st[0],
        "1": st[1],
        "2": st[2],
        "3": st[3],
        "4": st[4],
        "5": st[5],
        "6": st[6],
        "A": wh[0],
        "B": wh[1],
        "C": wh[2],
        "D": wh[3],
        "E": wh[4],
        "F": wh[5],
        "G": wh[6],
    }

    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            col = cmap[ch]
            if col is not None:
                put_px(img, x, y, col)

    # Fine details: salt frost rimming the lower wrist edge & rivets on top plane
    put_px(img, 7, 4, st[6])
    put_px(img, 14, 4, st[5])
    put_px(img, 18, 7, wh[4])
    put_px(img, 19, 6, wh[5])
    put_px(img, 17, 8, wh[0])

    return img


def build_buried_bronze_bathtub():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    brz = PAL["cha"]
    peb = PAL["concrete"]
    grv = PAL["asphalt"]
    ink = PAL["ink"]

    rng = random.Random(7331)

    # Helper for high rolled left slipper curve
    def left_lift(px):
        if px >= 19.5:
            return 0.0
        t = (19.5 - px) / 14.5
        return 5.6 * (t ** 1.45)

    # 1. Back / surrounding cave gravel bed (bathtub sits low inside it)
    gravel_back = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            wobble = 0.08 * math.sin(px * 0.75) + 0.06 * math.cos(py * 1.1 + px * 0.4)
            m_main, _, _ = ellipse_metric(px, py, 24.0, 23.8, 21.6, 6.4, 0.0)
            m_left, _, _ = ellipse_metric(px, py, 7.5, 22.0, 5.8, 4.4, -10.0)
            m_right, _, _ = ellipse_metric(px, py, 40.2, 22.2, 5.4, 4.2, 10.0)
            if min(m_main, m_left, m_right) + wobble <= 1.0 and py >= 16.5:
                gravel_back[y][x] = True

    # Generate angular gravel clast centers for crisp stony texture
    clasts = []
    for gy in range(17, 30, 2):
        for gx in range(3, 45, 3):
            cx = gx + rng.uniform(-0.7, 0.7)
            cy = gy + rng.uniform(-0.5, 0.5)
            rx = rng.uniform(1.3, 2.0)
            ry = rng.uniform(0.95, 1.45)
            tone = rng.choice([2, 3, 3, 4])
            clasts.append((cx, cy, rx, ry, tone))

    def shade_gravel(x, y):
        px, py = x + 0.5, y + 0.5
        best_d = 999.0
        best_c = None
        for cx, cy, rx, ry, tone in clasts:
            d = ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2
            if d < best_d:
                best_d = d
                best_c = (cx, cy, tone)
        if best_d > 0.92:
            return grv[1] if py < 27 else grv[0]
        cx, cy, tone = best_c
        tl = (cx - px) * 0.6 + (cy - py) * 0.9
        idx = tone + (1 if tl > 0.35 else (-1 if tl < -0.45 else 0))
        if px > 35:
            idx -= 1
        idx = max(1, min(5, idx))
        return grv[idx]

    apply_mask_with_outline(img, gravel_back, shade_gravel, grv[0])

    # 2. Oval bronze bathtub back wall, high rolled left end, and concave interior
    tub_cx, tub_cy = 24.5, 13.4
    tub_rx, tub_ry = 18.2, 5.4

    def rim_back_y(px):
        dx = max(-1.0, min(1.0, (px - tub_cx) / tub_rx))
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        return tub_cy - tub_ry * arc - left_lift(px)

    def rim_front_intact_y(px):
        dx = max(-1.0, min(1.0, (px - tub_cx) / tub_rx))
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        return tub_cy + tub_ry * arc - left_lift(px) * 0.62

    # Broken front rim dip profile between x=19 and x=32
    broken_offsets = {
        19: 0.8,
        20: 2.2,
        21: 2.9,
        22: 2.4,
        23: 3.4,
        24: 3.1,
        25: 3.7,
        26: 3.5,
        27: 2.8,
        28: 3.2,
        29: 2.3,
        30: 2.6,
        31: 1.5,
        32: 0.6,
    }

    # Build full tub mask (back rim + high rolled scroll + interior + front wall down to buried base)
    tub_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            # Main oval body & buried lower wall
            if 5.5 <= px <= 42.8:
                top_y = rim_back_y(px) - 1.4
                dx = max(-1.0, min(1.0, (px - 24.2) / 18.8))
                bot_y = 20.6 + 5.2 * math.sqrt(max(0.0, 1.0 - dx * dx))
                if top_y <= py <= bot_y:
                    tub_mask[y][x] = True
            # High outward-rolled scroll on the left end (x=3..13, y=2..14)
            m_scroll, _, _ = ellipse_metric(px, py, 7.6, 7.2, 4.4, 5.1, -22.0)
            if m_scroll <= 1.0 and py <= 14.5:
                tub_mask[y][x] = True

    def shade_tub_interior_and_back(x, y):
        px, py = x + 0.5, y + 0.5
        rby = rim_back_y(px)
        # Outward-curled high left rolled scroll (x < 12.5)
        if px < 11.2 and py < rby + 3.2:
            d_top = (py - 2.5) * 0.45 + (px - 4.0) * 0.22
            if d_top < 1.5:
                return brz[7]
            if d_top < 2.8:
                return brz[6]
            if d_top < 4.4:
                return brz[5]
            return brz[3] if px > 6.5 else brz[2]
        # Back & right rolled bronze rim
        if py <= rby + 1.1:
            if px < 22:
                return brz[7] if py < rby - 0.1 else brz[5]
            if px < 35:
                return brz[6] if py < rby - 0.1 else brz[4]
            return brz[5] if py < rby + 0.2 else brz[3]
        # Inner seam right below back rolled rim
        if py <= rby + 2.0:
            return brz[1] if px < 30 else brz[2]
        # Concave inner bronze basin wall (dark under high left overhang, warm lit on right inner wall)
        if px < 14.5:
            return brz[1] if px < 11.0 else brz[2]
        if px < 23.0:
            return brz[2]
        if px < 32.0:
            return brz[3]
        if px < 38.0:
            return brz[4]
        return brz[5]

    apply_mask_with_outline(img, tub_mask, shade_tub_interior_and_back, brz[0])

    # Add crisp curl shadow under the outward left bronze scroll
    for sy, sx in ((8, 4), (9, 4), (10, 5), (11, 5), (12, 6)):
        if tub_mask[sy][sx]:
            put_px(img, sx, sy, brz[1])
    for sy, sx in ((5, 9), (6, 9), (7, 8), (8, 8), (9, 8)):
        put_px(img, sx, sy, brz[0])

    # 3. Heap of pale pebbles inside the tub (rising prominently above the broken front rim)
    peb_mound = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            m1, _, _ = ellipse_metric(px, py, 25.0, 15.8, 11.4, 5.8, -2.0)
            m2, _, _ = ellipse_metric(px, py, 24.5, 13.8, 7.6, 4.4, 2.0)
            m3, _, _ = ellipse_metric(px, py, 20.0, 15.6, 5.5, 3.6, -8.0)
            m4, _, _ = ellipse_metric(px, py, 30.2, 15.8, 5.5, 3.5, 8.0)
            # Keep inside tub cavity bounds
            if min(m1, m2, m3, m4) <= 1.0 and py >= rim_back_y(px) + 1.6 and 12.5 <= px <= 37.5 and py <= 21.5:
                peb_mound[y][x] = True

    # Hand-placed + layered rounded pale pebbles across the 3D heap
    pebble_list = [
        # Upper back crest pebbles (visible well above broken front rim, y=10..13)
        (22.5, 11.2, 2.0, 1.4), (25.3, 10.7, 2.2, 1.5), (28.2, 11.4, 2.0, 1.4),
        (19.6, 12.4, 2.1, 1.4), (31.0, 12.6, 2.0, 1.4),
        # Middle heap pebbles (y=12..16)
        (16.8, 13.8, 2.1, 1.5), (21.2, 13.4, 2.2, 1.5), (24.4, 12.9, 2.3, 1.6),
        (27.5, 13.3, 2.2, 1.5), (30.4, 14.2, 2.1, 1.5), (33.5, 14.4, 2.1, 1.4),
        (14.5, 15.2, 2.0, 1.4), (18.6, 15.1, 2.2, 1.5), (22.6, 15.0, 2.3, 1.6),
        (26.2, 14.9, 2.2, 1.6), (29.4, 15.6, 2.1, 1.5), (32.6, 16.0, 2.0, 1.4), (35.4, 15.6, 1.9, 1.3),
        # Front/breach pebbles spilling into the broken front rim (y=16..20)
        (16.5, 16.8, 2.0, 1.4), (20.2, 16.9, 2.1, 1.5), (23.8, 16.8, 2.3, 1.6),
        (27.4, 16.9, 2.2, 1.5), (30.8, 17.2, 2.0, 1.4),
        (21.6, 18.5, 2.0, 1.4), (25.2, 18.6, 2.2, 1.5), (28.6, 18.4, 2.0, 1.4),
    ]

    def shade_pebbles(x, y):
        px, py = x + 0.5, y + 0.5
        best_m = 999.0
        best_p = None
        for cx, cy, rx, ry in pebble_list:
            m = ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2
            if m < best_m:
                best_m = m
                best_p = (cx, cy, rx, ry)
        if best_p is None or best_m > 0.96:
            return peb[1] if py < 16 else peb[0]
        cx, cy, rx, ry = best_p
        # 3D pebble sphere normal + overall mound top-left lighting
        nx = (px - cx) / rx
        ny = (py - cy) / ry
        peb_dot = -nx * 0.62 - ny * 0.78
        mound_light = (26.0 - px) * 0.05 + (15.5 - py) * 0.12
        val = 4.3 + peb_dot * 1.9 + mound_light
        idx = max(1, min(6, int(round(val))))
        return peb[idx]

    apply_mask_with_outline(img, peb_mound, shade_pebbles, peb[0])

    # 4. Front bronze bathtub wall, rolled intact ends, jagged broken front rim, and dents
    front_mask = [[False] * w for _ in range(h)]
    front_top_map = {}

    for x in range(5, 43):
        px = x + 0.5
        base_rim = rim_front_intact_y(px)
        dip = broken_offsets.get(x, 0.0)
        top_y = base_rim - 1.1 + dip
        front_top_map[x] = top_y
        dx = max(-1.0, min(1.0, (px - 24.2) / 18.8))
        bot_y = 20.6 + 5.2 * math.sqrt(max(0.0, 1.0 - dx * dx))
        for y in range(h):
            py = y + 0.5
            # Left high wall connects seamlessly up to the high rolled scroll
            if x <= 10:
                if py >= rim_back_y(px) + 2.5 and py <= bot_y and tub_mask[y][x]:
                    front_mask[y][x] = True
            else:
                if top_y <= py <= bot_y and tub_mask[y][x]:
                    front_mask[y][x] = True

    def shade_front_bronze(x, y):
        px, py = x + 0.5, y + 0.5
        top_y = front_top_map.get(x, 15.0)
        in_breach = 19 <= x <= 32

        # Intact thick rolled front rim (left-front and right-front) vs broken jagged rim (center)
        if x > 10 and py < top_y + (1.2 if in_breach else 2.3):
            if in_breach:
                # Sharp fractured bronze rim thickness catching light
                return brz[6] if (x % 2 == 0) else brz[5]
            # Intact rolled bronze lip
            if py < top_y + 1.3:
                return brz[7] if x < 17 else (brz[6] if x < 37 else brz[5])
            return brz[3] if x < 35 else brz[2]

        # Base cylindrical shading of the curved oval bronze exterior wall (light from top-left)
        hn = (px - 24.2) / 18.5
        vn = (py - 16.0) / 9.5
        if hn < -0.52:
            col = 6 if vn < 0.25 else 5
        elif hn < -0.15:
            col = 5 if vn < 0.55 else 4
        elif hn < 0.30:
            col = 4 if vn < 0.55 else 3
        elif hn < 0.68:
            col = 3 if vn < 0.50 else 2
        else:
            col = 2 if hn > 0.85 else 1

        # Dent 1: Broad concave hammered dent on front-left wall (x=12..17, y=17..21)
        m_d1, lx1, ly1 = ellipse_metric(px, py, 14.6, 19.2, 3.0, 2.1, -12.0)
        if m_d1 <= 1.0:
            # Inverted concave shading: dark upper-left, bright lower-right catchlight
            dent_dot = lx1 * 0.45 + ly1 * 0.70
            col = 6 if dent_dot > 0.55 else (5 if dent_dot > 0.15 else (1 if dent_dot < -0.35 else 2))

        # Dent 2: Buckled inward crease beneath the broken front rim (x=25..31, y=20..23)
        m_d2, lx2, ly2 = ellipse_metric(px, py, 28.0, 21.6, 3.1, 1.7, 10.0)
        if m_d2 <= 1.0:
            dent_dot = lx2 * 0.35 + ly2 * 0.75
            col = 5 if dent_dot > 0.35 else (1 if dent_dot < -0.20 else 2)

        # Dent 3: Smaller dent on right-front bronze curve (x=34..38, y=17..20)
        m_d3, lx3, ly3 = ellipse_metric(px, py, 36.0, 18.8, 2.2, 1.6, 15.0)
        if m_d3 <= 1.0:
            dent_dot = lx3 * 0.4 + ly3 * 0.7
            col = 4 if dent_dot > 0.25 else 1

        return brz[col]

    # Paint front wall with bronze outline on outer & broken-top silhouette
    for y in range(h):
        for x in range(w):
            if not front_mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not front_mask[ny][nx]:
                    # Keep seamless merge into high left scroll wall (x <= 11) unless true outer edge
                    if x <= 11 and 0 <= nx < w and 0 <= ny < h and tub_mask[ny][nx] and ny < y:
                        continue
                    is_edge = True
                    break
            if is_edge:
                put_px(img, x, y, brz[0])
            else:
                put_px(img, x, y, shade_front_bronze(x, y))

    # Emphasize fractured rim stubs at x=19 and x=32
    put_px(img, 19, 17, brz[6])
    put_px(img, 20, 18, brz[6])
    put_px(img, 31, 18, brz[5])
    put_px(img, 32, 17, brz[5])

    # 5. Foreground cave gravel overlapping the lower buried third of the bronze tub
    gravel_front = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not gravel_back[y][x]:
                continue
            px, py = x + 0.5, y + 0.5
            # Undulating gravel burial line across the front of the bathtub
            dx = (px - 24.2) / 19.5
            burial_y = 23.6 + 1.4 * (1.0 - min(1.2, dx * dx)) + 0.65 * math.sin(px * 0.65)
            if px < 7.2 or px > 41.5 or py >= burial_y:
                gravel_front[y][x] = True

    for y in range(h):
        for x in range(w):
            if not gravel_front[y][x]:
                continue
            is_outer = False
            is_top_contact = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not gravel_back[ny][nx]:
                    is_outer = True
                elif not gravel_front[ny][nx] and ny < y:
                    is_top_contact = True
            if is_outer or is_top_contact:
                put_px(img, x, y, grv[0])
            else:
                put_px(img, x, y, shade_gravel(x, y))

    # Deep contact shadow pocket right where dented bronze meets the dark cave gravel
    for x in range(9, 40):
        for y in range(21, 27):
            if gravel_front[y][x] and y > 0 and not gravel_front[y - 1][x] and front_mask[y - 1][x]:
                put_px(img, x, y, ink[0] if 14 <= x <= 34 else grv[0])

    # Two spilled pale pebbles resting on the dark cave gravel below the broken front rim
    spilled = [
        ((22, 25), [(0, 0, 6), (1, 0, 5), (0, 1, 4), (1, 1, 2)]),
        ((27, 26), [(0, 0, 5), (1, 0, 4), (0, 1, 3), (1, 1, 2)]),
    ]
    for (bx, by), pts in spilled:
        for ox in range(-1, 3):
            for oy in range(-1, 3):
                if (ox in (-1, 2)) and (oy in (-1, 2)):
                    continue
                put_px(img, bx + ox, by + oy, peb[0])
        for ox, oy, shade_i in pts:
            put_px(img, bx + ox, by + oy, peb[shade_i])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giants-overturned-goblet", (32, 32), build_giants_overturned_goblet()),
        ("fa-salt-rimmed-gauntlet", (32, 16), build_salt_rimmed_gauntlet()),
        ("fa-buried-bronze-bathtub", (48, 32), build_buried_bronze_bathtub()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()