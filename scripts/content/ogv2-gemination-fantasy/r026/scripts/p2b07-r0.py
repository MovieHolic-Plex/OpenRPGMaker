import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in P.values() for c in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, col)


def draw_shadow_oval(img, cx, cy, rx, ry):
    fill_ellipse(img, cx, cy, rx, ry, P["soil"][1])
    fill_ellipse(img, cx, cy, max(1, rx - 2), max(1, ry - 1), P["soil"][0])


def draw_morel(img, cx, top_y, cap_h, max_rx, stem_h, stem_rx, lean=0):
    cedar = P["cedar"]
    wood = P["wood"]
    cream = P["cream"]

    cap_bottom = top_y + cap_h
    stem_bottom = cap_bottom + stem_h

    # Stout cream stem first (drawn behind cap overhang)
    for dy in range(stem_h + 2):
        y = cap_bottom - 1 + dy
        t = dy / max(1, stem_h + 1)
        flare = int(round(1.2 * math.sin(t * math.pi * 0.85)))
        rx = stem_rx + (1 if t > 0.6 else 0)
        sx = cx + int(round(lean * 0.4))
        x0 = sx - rx
        x1 = sx + rx
        for x in range(x0, x1 + 1):
            is_bottom = (dy >= stem_h + 1) or (dy == stem_h and abs(x - sx) >= rx - 1)
            if x == x0 or x == x1 or is_bottom:
                c = cream[0]
            elif dy <= 1:
                c = cream[1]  # cast shadow directly under cap rim
            else:
                rel = (x - x0) / max(1, x1 - x0)
                if rel < 0.28:
                    c = cream[5]
                elif rel < 0.58:
                    c = cream[4]
                elif rel < 0.80:
                    c = cream[3]
                else:
                    c = cream[2]
                # subtle vertical stem crease
                if x == sx and dy % 2 == 0 and dy > 2:
                    c = cream[2]
            put_px(img, x, y, c)

    # Cap mask & base tawny ridge shading (3/4 view tapering conical cap)
    cap_mask = set()
    row_bounds = {}
    for dy in range(cap_h + 1):
        y = top_y + dy
        t = dy / max(1, cap_h)
        # Tapering profile: rounded top dome widening down to stout base, slight tuck at bottom rim
        if t < 0.82:
            s = t / 0.82
            rx = max(2, int(round(1.8 + (max_rx - 1.8) * (s ** 0.72))))
        else:
            s = (t - 0.82) / 0.18
            rx = max(2, int(round(max_rx - 1.2 * s)))
        row_cx = cx + int(round(lean * (1.0 - t)))
        x0, x1 = row_cx - rx, row_cx + rx
        row_bounds[y] = (x0, x1, row_cx)
        for x in range(x0, x1 + 1):
            cap_mask.add((x, y))

    # Paint cap base ridges + outline
    for (x, y) in cap_mask:
        dy = y - top_y
        t = dy / max(1, cap_h)
        x0, x1, row_cx = row_bounds[y]
        is_edge = any((x + dx, y + dy2) not in cap_mask for dx, dy2 in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, cedar[0])
        else:
            rel_x = (x - x0) / max(1, x1 - x0)
            # Top-left illumination across 3/4 upper dome and front ridges
            light = (1.0 - rel_x) * 0.62 + (1.0 - t) * 0.38
            if light > 0.74:
                c = cedar[5]
            elif light > 0.56:
                c = cedar[4]
            elif light > 0.38:
                c = cedar[3]
            else:
                c = cedar[2]
            put_px(img, x, y, c)

    return cap_mask, row_bounds


def carve_pit(img, cap_mask, px, py, pw, ph):
    cedar = P["cedar"]
    wood = P["wood"]
    # Carve a distinct honeycomb pit with dark interior & sunlit bottom-right ridge lip
    for dy in range(-1, ph + 1):
        for dx in range(-1, pw + 1):
            x, y = px + dx, py + dy
            if (x, y) not in cap_mask:
                continue
            # Ensure we don't overwrite the outer silhouette outline
            is_outer = any((x + ox, y + oy) not in cap_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_outer:
                continue

            if 0 <= dx < pw and 0 <= dy < ph:
                # Inside pit: darkest at top-left recess, slightly warmer deep brown at bottom-right inner wall
                if dx == 0 or dy == 0:
                    put_px(img, x, y, wood[1])
                elif dx == pw - 1 and dy == ph - 1 and pw >= 2 and ph >= 2:
                    put_px(img, x, y, cedar[2])
                else:
                    put_px(img, x, y, cedar[1])
            else:
                # Surrounding honeycomb ridge wall
                if (dy == -1 and 0 <= dx < pw) or (dx == -1 and 0 <= dy < ph):
                    # Upper-left outer ridge catches top-left light
                    put_px(img, x, y, cedar[5] if (dx + dy) < pw // 2 else cedar[4])
                elif (dy == ph and 0 <= dx < pw) or (dx == pw and 0 <= dy < ph):
                    # Lower-right ridge rim catches secondary highlight on top edge, shaded below
                    cur = img.getpixel((x, y))
                    if cur != wood[1] and cur != cedar[1]:
                        put_px(img, x, y, cedar[4] if dx < pw else cedar[3])


def make_wild_morel_pair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ground contact shadows for both stout stems
    draw_shadow_oval(img, 11, 28, 7, 2)
    draw_shadow_oval(img, 21, 29, 7, 2)
    # Unify overlap shadow
    fill_ellipse(img, 16, 28, 5, 2, P["soil"][0])

    # Left taller tawny morel (slightly back-left, leaning gently left)
    mask1, _ = draw_morel(img, cx=11, top_y=2, cap_h=17, max_rx=7, stem_h=8, stem_rx=4, lean=-1)
    # Few large unmistakable honeycomb pits across upper 3/4 plane & front face
    pits_left = [
        (8, 5, 2, 2),   (12, 5, 2, 2),
        (6, 9, 3, 2),   (11, 8, 3, 3),   (15, 9, 2, 2),
        (7, 13, 2, 3),  (11, 13, 3, 3),  (15, 13, 2, 2),
        (9, 17, 2, 2),  (13, 17, 2, 2),
    ]
    for px, py, pw, ph in pits_left:
        carve_pit(img, mask1, px, py, pw, ph)
    # Crisp specular ridge highlights on top-left crown
    put_px(img, 8, 4, P["cedar"][6])
    put_px(img, 9, 4, P["cedar"][6])
    put_px(img, 7, 8, P["cedar"][6])
    put_px(img, 10, 7, P["cedar"][5])

    # Right shorter stout tawny morel (front-right, overlapping slightly)
    mask2, _ = draw_morel(img, cx=21, top_y=8, cap_h=14, max_rx=6, stem_h=6, stem_rx=3, lean=1)
    pits_right = [
        (19, 10, 2, 2), (23, 11, 2, 2),
        (17, 14, 2, 2), (21, 14, 3, 2), (25, 15, 2, 2),
        (18, 18, 3, 2), (22, 18, 2, 2),
    ]
    for px, py, pw, ph in pits_right:
        carve_pit(img, mask2, px, py, pw, ph)
    put_px(img, 19, 9, P["cedar"][6])
    put_px(img, 18, 13, P["cedar"][6])
    put_px(img, 21, 13, P["cedar"][5])

    return img


def draw_chanterelle(img, cx, rim_y, rx, ry, base_y, stem_rx, wavy_amp=1.0, front_detail=False):
    ora = P["orange"]
    yel = P["yellow"]

    # Precompute wavy top funnel rim (front lip dips & waves, back lip rises slightly)
    top_front_y = {}
    top_back_y = {}
    for x in range(cx - rx, cx + rx + 1):
        nx = (x - cx) / max(1.0, float(rx))
        if abs(nx) > 1.0:
            continue
        span = math.sqrt(max(0.0, 1.0 - nx * nx))
        wave_f = wavy_amp * math.sin(nx * math.pi * 2.5 + 0.4)
        wave_b = 0.6 * wavy_amp * math.cos(nx * math.pi * 2.0)
        by = int(round(rim_y - ry * span + wave_b))
        fy = int(round(rim_y + ry * span + wave_f))
        if fy < by + 2:
            fy = by + 2
        top_back_y[x] = by
        top_front_y[x] = fy

    # Build full mushroom silhouette mask (top wavy bowl + flaring trumpet underside tapering into stem)
    body_mask = set()
    for x in range(cx - rx, cx + rx + 1):
        for y in range(top_back_y[x], top_front_y[x] + 1):
            body_mask.add((x, y))

    under_top = rim_y
    for y in range(under_top, base_y + 1):
        t = (y - under_top) / max(1.0, float(base_y - under_top))
        # Concave trumpet curve flaring from wide rim down to stout stem
        cur_rx = int(round(stem_rx + (rx - stem_rx) * ((1.0 - t) ** 1.55)))
        for x in range(cx - cur_rx, cx + cur_rx + 1):
            if x in top_back_y and y < top_back_y[x]:
                continue
            body_mask.add((x, y))

    # Paint underside & stem first, then top funnel bowl so the wavy front lip sits cleanly over the ridges
    for (x, y) in body_mask:
        is_outer = any((x + dx, y + dy) not in body_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            put_px(img, x, y, ora[0])
            continue

        in_top_bowl = (x in top_front_y) and (top_back_y[x] < y < top_front_y[x])
        if not in_top_bowl:
            # Underside / stem front face
            rel_x = (x - cx) / max(1.0, float(rx))
            if rel_x < -0.25:
                c = ora[4]
            elif rel_x < 0.25:
                c = ora[3]
            else:
                c = ora[2]
            put_px(img, x, y, c)

    # Paint 3/4 top concave funnel plane (clearly ~35-45% of mushroom height)
    for x in range(cx - rx + 1, cx + rx):
        by = top_back_y[x]
        fy = top_front_y[x]
        for y in range(by, fy + 1):
            if (x, y) not in body_mask:
                continue
            is_outer = any((x + dx, y + dy) not in body_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_outer:
                put_px(img, x, y, ora[0])
                continue

            # Concave funnel shading: depressed center pit is deeper apricot; outer wavy rim catches bright light
            dx_n = (x - cx) / max(1.0, float(rx))
            mid_y = 0.5 * (by + fy)
            dy_n = (y - mid_y) / max(1.0, 0.5 * (fy - by))
            dist_center = math.sqrt(dx_n * dx_n + dy_n * dy_n)

            if y == fy:
                # Front wavy lip highlight separating top funnel plane from ridged underside
                c = ora[5] if dx_n < 0.35 else ora[4]
            elif dist_center < 0.42:
                # Funnel hollow depression (shaded center)
                c = ora[2] if dx_n > -0.1 else ora[3]
            elif dist_center < 0.75:
                c = ora[4] if dx_n < 0.2 else ora[3]
            else:
                # Outer flared funnel rim (top-left brightest)
                c = ora[5] if (dx_n < 0.25 and dy_n < 0.3) else ora[4]
            put_px(img, x, y, c)

    # Thick decurrent ridges (false gills) running down underside into the stem
    ridge_offsets = [-0.72, -0.36, 0.0, 0.36, 0.72] if front_detail else [-0.55, 0.0, 0.55]
    for ro in ridge_offsets:
        for y in range(rim_y + 1, base_y):
            t = (y - rim_y) / max(1.0, float(base_y - rim_y))
            cur_rx = stem_rx + (rx - stem_rx) * ((1.0 - t) ** 1.55)
            rx_pos = int(round(cx + ro * (cur_rx - 1.0)))
            if (rx_pos, y) not in body_mask:
                continue
            # Skip if still inside top bowl
            if rx_pos in top_front_y and y <= top_front_y[rx_pos]:
                continue
            # Ensure we stay inside silhouette outline
            if any((rx_pos + dx, y + dy) not in body_mask for dx, dy in ((-1, 0), (1, 0), (0, 1))):
                continue

            # Thick sunlit apricot ridge with a dark furrow pixel immediately to its right
            ridge_col = ora[5] if ro <= 0.05 else ora[4]
            furrow_col = ora[2] if ro < 0 else ora[1]
            put_px(img, rx_pos, y, ridge_col)
            if (rx_pos + 1, y) in body_mask:
                if not any((rx_pos + 1 + dx, y + dy) not in body_mask for dx, dy in ((1, 0), (0, 1))):
                    if not (rx_pos + 1 in top_front_y and y <= top_front_y[rx_pos + 1]):
                        put_px(img, rx_pos + 1, y, furrow_col)


def make_golden_chanterelles():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Soft opaque contact shadow across the forest floor under the 3 low apricot mushrooms
    draw_shadow_oval(img, 8, 13, 6, 2)
    draw_shadow_oval(img, 24, 13, 6, 2)
    draw_shadow_oval(img, 16, 14, 8, 2)

    # Back-left low flared apricot chanterelle
    draw_chanterelle(img, cx=7, rim_y=4, rx=6, ry=2, base_y=12, stem_rx=2, wavy_amp=0.9, front_detail=False)

    # Back-right low flared apricot chanterelle
    draw_chanterelle(img, cx=24, rim_y=5, rx=6, ry=2, base_y=12, stem_rx=2, wavy_amp=0.9, front_detail=False)

    # Hero front-center wavy chanterelle with thick decurrent ridges running down into its stout stem
    draw_chanterelle(img, cx=16, rim_y=6, rx=8, ry=3, base_y=14, stem_rx=3, wavy_amp=1.2, front_detail=True)

    # Extra crisp specular accents on the wavy front funnel rim
    put_px(img, 11, 7, P["yellow"][5])
    put_px(img, 12, 8, P["yellow"][5])
    put_px(img, 3, 4, P["yellow"][5])
    put_px(img, 20, 5, P["yellow"][5])

    return img


def make_split_river_birch():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cha = P["cha"]
    wood = P["wood"]
    cream = P["cream"]
    fol = P["foliage"]

    # Ground contact shadow beneath forked root flare
    draw_shadow_oval(img, 16, 45, 9, 2)
    fill_ellipse(img, 16, 44, 7, 2, P["soil"][0])

    # 1. Build cinnamon trunk & V-fork branches below crown
    trunk_mask = set()

    # Main trunk from y=25 down to root flare at y=44
    for y in range(25, 45):
        t = (y - 25) / 19.0
        shift = int(round(0.7 * math.sin(t * math.pi)))
        cx = 15 + shift
        rx = 3
        if y >= 41:
            rx = 4 + (1 if y >= 43 else 0)
        for x in range(cx - rx, cx + rx + 1):
            # Carve slight root notch at very bottom center
            if y == 44 and abs(x - cx) == 1:
                continue
            trunk_mask.add((x, y))

    # Left fork branch rising from (14, 27) up-left into crown at (10, 17)
    for y in range(17, 28):
        t = (27 - y) / 10.0
        bx = int(round(14.5 - 4.5 * t))
        rx = 2 if y < 24 else 3
        for x in range(bx - rx, bx + rx + 1):
            trunk_mask.add((x, y))

    # Right fork branch rising from (16, 27) up-right into crown at (22, 18)
    for y in range(18, 28):
        t = (27 - y) / 9.0
        bx = int(round(16.0 + 5.8 * t))
        rx = 2
        for x in range(bx - rx, bx + rx + 1):
            trunk_mask.add((x, y))

    # Paint cinnamon bark with cylindrical 3/4 shading + dark lenticel dashes
    row_spans = {}
    for (x, y) in trunk_mask:
        if y not in row_spans:
            xs = [px for (px, py) in trunk_mask if py == y]
            row_spans[y] = (min(xs), max(xs))

    # Determine fork split gap so inner fork edges also get outlined cleanly
    for (x, y) in trunk_mask:
        is_edge = any((x + dx, y + dy) not in trunk_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, cha[0])
        else:
            # Find local horizontal segment (important where left & right branches split)
            lx = x
            while (lx - 1, y) in trunk_mask:
                lx -= 1
            rx_end = x
            while (rx_end + 1, y) in trunk_mask:
                rx_end += 1
            rel = (x - lx) / max(1, rx_end - lx)

            # Cast shadow directly beneath foliage canopy (y < 23)
            if y < 22:
                c = cha[2] if rel < 0.5 else cha[1]
            else:
                if rel < 0.25:
                    c = cha[5]
                elif rel < 0.55:
                    c = cha[4]
                elif rel < 0.80:
                    c = cha[3]
                else:
                    c = cha[2]
            put_px(img, x, y, c)

    # Warm cinnamon inner bark striations & dark horizontal birch lenticels
    lenticels = [(14, 29), (15, 29), (16, 33), (17, 33), (13, 37), (14, 37), (16, 40), (17, 40), (10, 23), (20, 23)]
    for lx, ly in lenticels:
        if (lx, ly) in trunk_mask:
            put_px(img, lx, ly, cha[1])
    # Exposed rich reddish-cinnamon patches under peeling curls
    for py in range(29, 35):
        put_px(img, 13, py, P["brick"][4] if py % 2 == 0 else cha[4])
    for py in range(34, 40):
        put_px(img, 17, py, P["brick"][3] if py % 2 == 0 else cha[3])

    # 2. Two broad curls of cream bark peeling back from the cinnamon trunk
    # Curl 1 (upper-left broad peeling sheet curling outward to the left at y=28..35)
    curl1_pixels = [
        # Outer cream outline & bright curled scroll sticking out left of trunk (x=9..14, y=28..34)
        (10, 28, cream[0]), (11, 28, cream[0]), (12, 28, cream[0]), (13, 28, cream[1]),
        (9, 29, cream[0]),  (10, 29, cream[6]), (11, 29, cream[5]), (12, 29, cream[5]), (13, 29, cream[4]),
        (8, 30, cream[0]),  (9, 30, cream[6]),  (10, 30, cream[6]), (11, 30, cream[4]), (12, 30, cream[5]), (13, 30, cream[3]),
        (8, 31, cream[0]),  (9, 31, cream[5]),  (10, 31, cream[4]), (11, 31, cream[2]), (12, 31, cream[5]), (13, 31, cream[4]),
        (9, 32, cream[0]),  (10, 32, cream[5]), (11, 32, cream[3]), (12, 32, cream[4]), (13, 32, cream[3]),
        (10, 33, cream[0]), (11, 33, cream[4]), (12, 33, cream[0]),
    ]
    # Cast shadow on trunk immediately below curl 1
    put_px(img, 12, 34, cha[1])
    put_px(img, 13, 33, cha[1])
    for x, y, c in curl1_pixels:
        put_px(img, x, y, c)

    # Curl 2 (lower-right broad peeling cream curl unfurling outward right at y=33..40)
    curl2_pixels = [
        (17, 33, cream[1]), (18, 33, cream[0]), (19, 33, cream[0]), (20, 33, cream[0]),
        (16, 34, cream[4]), (17, 34, cream[5]), (18, 34, cream[5]), (19, 34, cream[6]), (20, 34, cream[5]), (21, 34, cream[0]),
        (16, 35, cream[3]), (17, 35, cream[4]), (18, 35, cream[2]), (19, 35, cream[5]), (20, 35, cream[6]), (21, 35, cream[4]), (22, 35, cream[0]),
        (17, 36, cream[3]), (18, 36, cream[4]), (19, 36, cream[2]), (20, 36, cream[5]), (21, 36, cream[4]), (22, 36, cream[0]),
        (18, 37, cream[0]), (19, 37, cream[3]), (20, 37, cream[4]), (21, 37, cream[0]),
        (19, 38, cream[0]), (20, 38, cream[0]),
    ]
    put_px(img, 17, 37, cha[1])
    put_px(img, 18, 38, cha[1])
    for x, y, c in curl2_pixels:
        put_px(img, x, y, c)

    # Remaining intact cream bark band higher near fork junction for unmistakable birch contrast
    for bx, by, bc in [
        (14, 26, cream[5]), (15, 26, cream[4]), (16, 26, cream[3]),
        (14, 27, cream[4]), (15, 27, cream[3]),
    ]:
        if (bx, by) in trunk_mask:
            put_px(img, bx, by, bc)

    # 3. Compact green crown in 3/4 top-down view (y=2..21, x=3..28)
    # Composed of overlapping leaf puffs so the silhouette is crisp, organic, and clearly shows a broad sunlit top plane
    crown_lobes = [
        (16, 10, 10, 7),  # central main dome
        (10, 13, 7, 6),   # left fork lobe
        (22, 13, 7, 6),   # right fork lobe
        (14, 7, 7, 5),    # upper-left crown puff
        (19, 8, 6, 5),    # upper-right crown puff
        (16, 15, 8, 5),   # front center foliage mass
    ]
    crown_mask = set()
    for lcx, lcy, lrx, lry in crown_lobes:
        for y in range(lcy - lry - 1, lcy + lry + 2):
            for x in range(lcx - lrx - 1, lcx + lrx + 2):
                dx = (x - lcx) / float(lrx)
                dy = (y - lcy) / float(lry)
                if dx * dx + dy * dy <= 1.0:
                    crown_mask.add((x, y))

    # Carve subtle organic leaf notches on outer rim so it reads as leafy clusters, not a smooth plastic oval
    notches = [(3, 13), (28, 13), (6, 7), (25, 8), (15, 20), (16, 20)]
    for nx, ny in notches:
        crown_mask.discard((nx, ny))

    # Base crown fill with 3/4 top-plane vs front-face lighting
    # Top plane (~y=2..11, ~45% of crown height) is sunlit; lower front face (y=12..20) steps into rich leaf shadow
    for (x, y) in crown_mask:
        is_outer = any((x + dx, y + dy) not in crown_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            put_px(img, x, y, fol[0])
            continue

        # Compute global directional light from top-left + 3/4 top-plane boost
        nx = (x - 16.0) / 13.0
        ny = (y - 11.0) / 9.5
        top_plane = y <= 11
        light = -nx * 0.42 - ny * 0.58 + (0.15 if top_plane else -0.10)

        if light > 0.42:
            c = fol[5]
        elif light > 0.14:
            c = fol[4]
        elif light > -0.16:
            c = fol[3]
        elif light > -0.42:
            c = fol[2]
        else:
            c = fol[1]
        put_px(img, x, y, c)

    # Sculpt distinct overlapping leaf clusters inside the crown so volume & top plane pop at 1x
    leaf_clusters = [
        # Upper sunlit top-plane leaf puffs (brightest top-left highlights)
        (12, 6, 4, 2, fol[6], fol[5], fol[4]),
        (18, 6, 3, 2, fol[5], fol[5], fol[4]),
        (8, 10, 4, 2, fol[6], fol[5], fol[4]),
        (15, 9, 4, 3, fol[6], fol[5], fol[4]),
        (21, 10, 4, 2, fol[5], fol[4], fol[3]),
        # Mid-front foliage clusters bridging top plane and front face
        (11, 14, 4, 2, fol[5], fol[4], fol[2]),
        (17, 14, 4, 2, fol[5], fol[4], fol[2]),
        (23, 14, 3, 2, fol[4], fol[3], fol[1]),
        # Lower front skirt clusters with deep underside crevices
        (9, 17, 3, 2, fol[3], fol[2], fol[1]),
        (15, 17, 3, 2, fol[4], fol[3], fol[1]),
        (21, 17, 3, 2, fol[3], fol[2], fol[1]),
    ]

    for ccx, ccy, crx, cry, c_hi, c_mid, c_sh in leaf_clusters:
        for dy in range(-cry, cry + 1):
            for dx in range(-crx, crx + 1):
                if (dx / max(1.0, float(crx))) ** 2 + (dy / max(1.0, float(cry))) ** 2 > 1.0:
                    continue
                px, py = ccx + dx, ccy + dy
                if (px, py) not in crown_mask:
                    continue
                is_outer = any((px + ox, py + oy) not in crown_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
                if is_outer:
                    continue
                if dy < 0 and dx <= 0:
                    put_px(img, px, py, c_hi)
                elif dy <= 0:
                    put_px(img, px, py, c_mid)
                elif dy == cry:
                    # Subtle dark cluster separation crease underneath puff
                    put_px(img, px, py, c_sh)

    return img


def verify_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: unauthorized color {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wild-morel-pair", (32, 32), make_wild_morel_pair()),
        ("fa-golden-chanterelles", (32, 16), make_golden_chanterelles()),
        ("fa-split-river-birch", (32, 48), make_split_river_birch()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()