import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_copper_bath_rockers() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cop = RAMPS["orange"]
    deep_in = RAMPS["brick"][0]
    iron = RAMPS["kuro"]
    sh_soft = RAMPS["pavement"][0]
    sh_dark = RAMPS["asphalt"][0]

    # Ground contact shadow under bath belly and rockers
    hline(img, 10, 21, 27, sh_dark)
    hline(img, 9, 22, 28, sh_soft)
    hline(img, 11, 20, 28, sh_dark)
    hline(img, 6, 10, 29, sh_soft)
    hline(img, 21, 25, 29, sh_soft)
    hline(img, 6, 10, 30, sh_soft)
    hline(img, 7, 9, 30, sh_dark)
    hline(img, 21, 25, 30, sh_soft)
    hline(img, 22, 24, 30, sh_dark)

    # Rear rocker runner heels peeking out from behind lower bath curve
    for y, cL, cR in [(20, iron[0], iron[0]), (21, iron[3], iron[2]), (22, iron[2], iron[1]), (23, iron[0], iron[0])]:
        px(img, 4, y, iron[0])
        px(img, 5, y, cL)
        px(img, 26, y, cR)
        px(img, 27, y, iron[0])

    # Slipper-bath rim curves and hammered belly bounds per column x in 4..27
    top_y = {}
    front_top = {}
    front_bot = {}
    base_y = {}
    for x in range(4, 28):
        dx = abs(x - 15.5)
        if dx <= 2.5:
            top_y[x] = 1
        elif dx <= 4.5:
            top_y[x] = 2
        elif dx <= 6.5:
            top_y[x] = 3
        elif dx <= 7.5:
            top_y[x] = 4
        elif dx <= 8.5:
            top_y[x] = 5
        elif dx <= 9.5:
            top_y[x] = 6
        elif dx <= 10.5:
            top_y[x] = 8
        else:
            top_y[x] = 10

        if dx <= 3.5:
            front_top[x], front_bot[x] = 16, 18
        elif dx <= 6.5:
            front_top[x], front_bot[x] = 15, 17
        elif dx <= 8.5:
            front_top[x], front_bot[x] = 14, 16
        elif dx <= 9.5:
            front_top[x], front_bot[x] = 13, 15
        elif dx <= 10.5:
            front_top[x], front_bot[x] = 12, 14
        else:
            front_top[x], front_bot[x] = 10, 13

        if dx <= 4.5:
            base_y[x] = 26
        elif dx <= 6.5:
            base_y[x] = 25
        elif dx <= 7.5:
            base_y[x] = 24
        elif dx <= 8.5:
            base_y[x] = 23
        elif dx <= 9.5:
            base_y[x] = 21
        elif dx <= 10.5:
            base_y[x] = 18
        else:
            base_y[x] = 13

    # 1) Fill deep oval opening and raised backrest interior
    for x in range(5, 27):
        y_in_start = top_y[x] + 2
        y_in_end = front_top[x] - 1
        if y_in_start > y_in_end:
            continue
        for y in range(y_in_start, y_in_end + 1):
            # Concave interior lighting: top-left light shadows left inner wall and lights right inner backrest
            depth_ratio = (y - y_in_start) / max(1, (y_in_end - y_in_start + 1))
            if y >= 13 or (y >= 11 and x <= 14):
                col = deep_in if (y >= 14 or x <= 11) else cop[0]
            elif x <= 8:
                col = cop[0]
            elif x <= 12:
                col = cop[1] if depth_ratio < 0.65 else cop[0]
            elif x <= 16:
                col = cop[2] if depth_ratio < 0.55 else cop[1]
            elif x <= 21:
                if depth_ratio < 0.35:
                    col = cop[3]
                elif depth_ratio < 0.72:
                    col = cop[2]
                else:
                    col = cop[1]
            else:
                col = cop[3] if depth_ratio < 0.5 else cop[2]

            # Subtle hammered facet dints inside the lit raised backrest
            if col in (cop[2], cop[3]) and ((x // 2 + y) % 3 == 0) and y <= 10:
                col = cop[4] if (x >= 18 and y <= 7) else cop[3]
            if y == y_in_start:
                # Undercut lip directly beneath the back rolled rim
                col = cop[1] if x >= 15 else cop[0]
            px(img, x, y, col)

    # 2) Exterior hammered copper body below front rolled rim
    for x in range(5, 27):
        yb_start = front_bot[x] + 1
        yb_end = base_y[x]
        if yb_start > yb_end:
            continue
        for y in range(yb_start, yb_end + 1):
            if y == yb_end or x == 5 or x == 26:
                px(img, x, y, cop[0])
                continue
            if x == 6 and y >= yb_end - 1:
                px(img, x, y, cop[0])
                continue
            if x == 25 and y >= yb_end - 1:
                px(img, x, y, cop[0])
                continue

            # Cylindrical top-left lighting across front copper belly
            if x <= 7:
                base_idx = 2
            elif x <= 13:
                base_idx = 4
            elif x <= 18:
                base_idx = 3
            elif x <= 22:
                base_idx = 2
            else:
                base_idx = 1

            # Hammered copper scalloped 2x2 facet modulation
            cell_x = (x + (y % 2)) // 2
            in_facet_tl = ((x + (y % 2)) % 2 == 0)
            mod = 0
            if (cell_x + y // 2) % 2 == 0:
                mod = 1 if (not in_facet_tl and x <= 19) else (-1 if in_facet_tl and x >= 12 else 0)

            # Dark undercut immediately under front rolled rim & lower belly curve shadow
            if y == yb_start:
                idx = max(0, base_idx - 2) if x >= 15 else max(1, base_idx - 1)
            elif y >= yb_end - 1:
                idx = max(1, base_idx - 1) if x <= 16 else 0
            else:
                idx = max(1, min(5, base_idx + mod))
                if idx == 5 and (x < 8 or x > 12 or y > 22):
                    idx = 4
            px(img, x, y, cop[idx])

    # Ensure outer side contour of copper belly is cleanly outlined in cop[0]
    for y in range(14, 27):
        row_xs = [x for x in range(4, 28) if img.getpixel((x, y))[3] == 255]
        if row_xs:
            px(img, min(row_xs), y, cop[0])
            px(img, max(row_xs), y, cop[0])

    # 3) Rolled copper rim (raised back arch + side sweep + lower front arch)
    for x in range(4, 28):
        ty = top_y[x]
        px(img, x, ty, cop[0])
        if x in (4, 27):
            for y in range(ty + 1, front_bot[x]):
                px(img, x, y, cop[0] if x == 27 and y >= 12 else (cop[4] if x == 4 else cop[2]))
            px(img, x, front_bot[x], cop[0])
            continue

        # Back rolled rim highlight
        if x <= 14:
            rim_hi = cop[5] if 7 <= x <= 13 else cop[4]
        elif x <= 21:
            rim_hi = cop[4]
        else:
            rim_hi = cop[3]
        px(img, x, ty + 1, cop[0] if x in (4, 27) else rim_hi)

        # Side bridge where back rim sweeps smoothly into front rim
        if x in (5, 26):
            for y in range(ty + 2, front_top[x]):
                px(img, x, y, cop[4] if x == 5 else cop[2])

        # Front rolled rim (3px thick roll: inner lip, bright crest, outer lip)
        ft, fb = front_top[x], front_bot[x]
        px(img, x, ft, cop[2] if x <= 12 else cop[1])
        if 7 <= x <= 14:
            f_crest = cop[5]
        elif 5 <= x <= 19:
            f_crest = cop[4]
        elif x <= 23:
            f_crest = cop[3]
        else:
            f_crest = cop[2]
        px(img, x, ft + 1, f_crest)
        px(img, x, fb, cop[1] if x <= 15 else cop[0])

    # Clean outer top-left / top-right outline pixels along raised back slope
    for x in range(5, 27):
        px(img, x, top_y[x], cop[0])
    px(img, 4, 10, cop[0])
    px(img, 4, 13, cop[0])
    px(img, 27, 10, cop[0])
    px(img, 27, 13, cop[0])

    # 4) Two black wrought-iron rocker runners emerging under the bath and curling up in front
    left_rocker = {
        19: [(5, 0), (6, 0), (7, 0)],
        20: [(4, 0), (5, 4), (6, 5), (7, 3), (8, 0)],
        21: [(3, 0), (4, 4), (5, 3), (6, 0), (7, 4), (8, 0)],
        22: [(3, 0), (4, 4), (5, 2), (6, 0), (7, 0), (8, 0)],
        23: [(3, 0), (4, 3), (5, 2), (6, 0)],
        24: [(3, 0), (4, 3), (5, 2), (6, 0), (8, 0), (9, 3), (10, 0)],
        25: [(4, 0), (5, 3), (6, 2), (7, 0), (8, 0), (9, 2), (10, 0)],
        26: [(4, 0), (5, 4), (6, 3), (7, 2), (8, 3), (9, 2), (10, 0)],
        27: [(5, 0), (6, 3), (7, 4), (8, 3), (9, 2), (10, 0)],
        28: [(6, 0), (7, 2), (8, 2), (9, 1), (10, 0)],
        29: [(7, 0), (8, 0), (9, 0)],
    }
    for y, pts in left_rocker.items():
        for x, shade in pts:
            px(img, x, y, iron[shade])
            rx = 31 - x
            # Adjust right rocker lighting for top-left light source
            r_shade = shade
            if shade == 5:
                r_shade = 4
            elif shade == 4:
                r_shade = 3
            elif shade == 3:
                r_shade = 2
            px(img, rx, y, iron[r_shade])

    return img


def draw_forge_mitten_press() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    rus = RAMPS["aka"]
    cuf = RAMPS["cha"]
    stn = RAMPS["ibushi"]
    sh_soft = RAMPS["pavement"][0]
    sh_dark = RAMPS["asphalt"][0]

    # Contact shadows under both mitts and central stone
    hline(img, 4, 12, 15, sh_soft)
    hline(img, 6, 11, 15, sh_dark)
    hline(img, 19, 27, 15, sh_soft)
    hline(img, 20, 25, 15, sh_dark)
    hline(img, 13, 18, 12, sh_dark)
    hline(img, 14, 17, 13, sh_soft)

    # Left broad russet forge mitt (x in 1..14, y in 0..14)
    # Row specification: list of (x_start, x_end) spans for left mitt silhouette
    left_spans = {
        0: [(6, 10)],
        1: [(5, 12)],
        2: [(4, 13)],
        3: [(4, 13)],
        4: [(4, 13)],
        5: [(1, 3), (5, 13)],  # Clear opposing thumb cleft at x=4, y=5
        6: [(1, 13)],
        7: [(1, 13)],
        8: [(1, 13)],
        9: [(2, 13)],
        10: [(4, 13)],         # Wrist indent before flared cuff
        11: [(3, 13)],
        12: [(3, 13)],
        13: [(3, 12)],
        14: [(4, 11)],
    }

    # Helper to draw both left mitt and mirrored right mitt with proper top-left lighting
    for side in ("left", "right"):
        for y, spans in left_spans.items():
            for xs, xe in spans:
                for lx in range(xs, xe + 1):
                    x = lx if side == "left" else (31 - lx)

                    # Check boundary outline in mitt silhouette
                    is_outline = False
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ny = y + dy
                        nlx = lx + dx
                        inside_nb = False
                        if ny in left_spans:
                            for nxs, nxe in left_spans[ny]:
                                if nxs <= nlx <= nxe:
                                    inside_nb = True
                                    break
                        if not inside_nb:
                            is_outline = True
                            break

                    is_cuff = (y >= 10)
                    ramp = cuf if is_cuff else rus

                    if is_outline:
                        px(img, x, y, ramp[0])
                        continue

                    if not is_cuff:
                        # Russet leather rounded tip, palm, and opposing thumb
                        if side == "left":
                            if y <= 2 and lx <= 9:
                                col = rus[6] if lx <= 7 else rus[5]
                            elif lx <= 3 and 6 <= y <= 7:
                                col = rus[5]  # Lit thumb top
                            elif lx == 5 and 6 <= y <= 8:
                                col = rus[2]  # Thumb base stitch crease
                            elif lx >= 9:
                                col = rus[1] if lx >= 10 else rus[2]  # Compressed under stone
                            elif y <= 4:
                                col = rus[5] if lx <= 7 else rus[4]
                            else:
                                col = rus[4] if lx <= 7 else rus[3]
                        else:
                            # Right mitt shaded slightly more on outer right edge, lit on upper-left curves
                            if y <= 2 and lx >= 8:
                                col = rus[5]
                            elif y <= 3:
                                col = rus[4] if lx >= 7 else rus[3]
                            elif lx <= 3 and y == 6:
                                col = rus[4]  # Right thumb upper edge
                            elif lx <= 3 and y >= 8:
                                col = rus[2]  # Right thumb shaded bottom-right
                            elif lx == 5 and 6 <= y <= 8:
                                col = rus[1]  # Thumb base crease
                            elif lx >= 10:
                                col = rus[1]  # Compressed under stone
                            else:
                                col = rus[3] if lx >= 6 else rus[2]

                        # Subtle leather grain / stitch dots along rounded tip
                        if y == 2 and lx in (6, 8):
                            col = rus[6] if side == "left" else rus[5]
                        px(img, x, y, col)
                    else:
                        # Broad flared gauntlet cuff (y in 10..14)
                        if y == 10:
                            # Welted seam separating palm from cuff
                            col = cuf[2] if lx < 9 else cuf[1]
                        elif y == 13:
                            # Lower stitched cuff trim & dark opening lip
                            col = cuf[1] if 5 <= lx <= 10 else cuf[2]
                        else:
                            if lx >= 9 and y <= 12:
                                col = cuf[1]  # Cast shadow from heavy stone slab
                            elif side == "left":
                                col = cuf[6] if (y == 11 and lx in (5, 7)) else (cuf[5] if lx <= 7 else cuf[4])
                            else:
                                col = cuf[5] if (y == 11 and lx in (7, 8)) else (cuf[4] if lx >= 6 else cuf[3])
                        px(img, x, y, col)

    # Central square gray pressing stone (x in 10..21, y in 2..11)
    # Top plane: y = 2..6 (40% of height), Front vertical face: y = 7..11
    rect(img, 10, 2, 21, 11, stn[0])

    # Top square face (x in 11..20, y in 3..6)
    for y in range(3, 7):
        for x in range(11, 21):
            if y == 3:
                col = stn[7] if x <= 13 else (stn[6] if x <= 18 else stn[5])
            elif x == 11:
                col = stn[6]
            elif y == 6:
                # Front ridge bevel between top plane and front face
                col = stn[6] if x <= 16 else stn[5]
            elif x == 20:
                col = stn[4]
            else:
                col = stn[5]
            px(img, x, y, col)

    # Subtle stone surface pitting and hairline chisel mark on top face
    px(img, 14, 4, stn[6])
    px(img, 17, 4, stn[4])
    px(img, 18, 5, stn[3])
    px(img, 13, 5, stn[4])

    # Front vertical face of stone block (x in 11..20, y in 7..10)
    for y in range(7, 11):
        for x in range(11, 21):
            if y == 10:
                col = stn[2] if x <= 15 else stn[1]
            elif x == 11:
                col = stn[4]
            elif x <= 14:
                col = stn[4] if y == 7 else stn[3]
            elif x <= 18:
                col = stn[3] if y <= 8 else stn[2]
            else:
                col = stn[2] if y == 7 else stn[1]
            px(img, x, y, col)

    # Weathered stone detail on front face & chipped top-right corner
    px(img, 15, 8, stn[2])
    px(img, 16, 8, stn[4])
    px(img, 12, 9, stn[2])
    px(img, 10, 2, (0, 0, 0, 0)) if False else None  # Keep crisp square corners

    return img


def draw_riveted_lunch_pail() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    iron_b = RAMPS["tile"]
    cop = RAMPS["orange"]
    stl = RAMPS["steel"]
    brs = RAMPS["yellow"]
    sh_soft = RAMPS["pavement"][0]
    sh_dark = RAMPS["asphalt"][0]

    # Ground contact shadow
    hline(img, 6, 25, 29, sh_soft)
    hline(img, 8, 23, 29, sh_dark)
    hline(img, 8, 23, 30, sh_soft)

    # 1) Soot-blue iron pail body (x in 5..26, y in 16..28)
    for y in range(16, 29):
        for x in range(5, 27):
            if y == 28 and x in (5, 26):
                continue
            if y == 28 or x in (5, 26) or (y == 27 and x in (6, 25) and False):
                px(img, x, y, iron_b[0])
                continue
            if y == 27 and x in (5, 26):
                px(img, x, y, iron_b[0])
                continue

            # Cast shadow directly beneath overhanging copper lid
            if y == 16:
                col = iron_b[1] if x <= 12 else iron_b[0]
            # Left vertical riveted corner strap (x = 6..7)
            elif x in (6, 7):
                col = iron_b[4] if x == 6 else iron_b[3]
                if y == 17:
                    col = iron_b[5] if x == 6 else iron_b[4]
            # Right vertical riveted corner strap (x = 24..25)
            elif x in (24, 25):
                col = iron_b[2] if x == 24 else iron_b[1]
            # Bottom reinforced iron band (y = 25..27)
            elif y >= 25:
                if y == 25:
                    col = iron_b[4] if x <= 12 else (iron_b[3] if x <= 19 else iron_b[2])
                elif y == 26:
                    col = iron_b[3] if x <= 13 else (iron_b[2] if x <= 20 else iron_b[1])
                else:
                    col = iron_b[1] if x <= 15 else iron_b[0]
            # Main front soot-blue iron panel
            else:
                if x <= 11:
                    col = iron_b[3]
                elif x <= 19:
                    col = iron_b[2]
                else:
                    col = iron_b[1]
                # Subtle diagonal metallic sheen on front-left iron face
                if (x + y) in (27, 28) and 8 <= x <= 12 and 17 <= y <= 22:
                    col = iron_b[4]
            px(img, x, y, col)

    # Corner rounding at bottom outline
    px(img, 6, 27, iron_b[1])
    px(img, 25, 27, iron_b[0])

    # Iron rivets along left/right vertical straps and bottom reinforce skirt
    for ry in (18, 21, 24):
        px(img, 7, ry, iron_b[6])
        px(img, 7, ry + 1, iron_b[1])
        px(img, 24, ry, iron_b[4])
        px(img, 24, ry + 1, iron_b[0])

    for rx in (10, 13, 18, 21):
        px(img, rx, 26, iron_b[5] if rx <= 14 else iron_b[4])
        px(img, rx, 27, iron_b[0])

    # 2) Pitched copper lid (x in 4..27, y in 7..15)
    # Hipped/pitched geometry: top outline y=7, foreshortened back slope y=8, ridge crest y=9,
    # front & side pitched slopes y=10..13, vertical overhanging lid rim y=14..15
    lid_bounds = {
        7: (9, 22),
        8: (8, 23),
        9: (7, 24),
        10: (6, 25),
        11: (5, 26),
        12: (4, 27),
        13: (4, 27),
        14: (4, 27),
        15: (4, 27),
    }
    for y, (xl, xr) in lid_bounds.items():
        for x in range(xl, xr + 1):
            if y in (7, 15) or x in (xl, xr):
                px(img, x, y, cop[0])
                continue
            if y == 8:
                # Upper/back slope visible above ridge peak
                px(img, x, y, cop[3] if x <= 16 else cop[2])
            elif y == 9:
                # Bright horizontal pitched ridge peak
                if x == 8:
                    px(img, x, y, cop[4])
                elif x == 23:
                    px(img, x, y, cop[2])
                else:
                    px(img, x, y, cop[5] if x <= 17 else cop[4])
            elif 10 <= y <= 13:
                hip_l = 9 - (y - 9)
                hip_r = 22 + (y - 9)
                if x < hip_l:
                    # Left hipped slope facing top-left light directly
                    col = cop[5] if x == hip_l - 1 or y <= 11 else cop[4]
                elif x == hip_l:
                    # Bright left hip ridge seam
                    col = cop[5]
                elif x == hip_r:
                    # Right hip ridge seam
                    col = cop[3] if y <= 11 else cop[2]
                elif x > hip_r:
                    # Shaded right hipped slope
                    col = cop[1] if x >= hip_r + 2 else cop[2]
                else:
                    # Main front pitched copper slope
                    if x <= 13 and y <= 11:
                        col = cop[4]
                    elif x <= 18:
                        col = cop[3]
                    elif x <= 22:
                        col = cop[2]
                    else:
                        col = cop[1]
                    if y == 13:
                        # Bright eaves break above vertical lid lip
                        col = cop[4] if x <= 15 else (cop[3] if x <= 21 else cop[2])
                px(img, x, y, col)
            elif y == 14:
                # Overhanging vertical copper lid band
                if x <= 9:
                    col = cop[4]
                elif x <= 17:
                    col = cop[3]
                elif x <= 22:
                    col = cop[2]
                else:
                    col = cop[1]
                px(img, x, y, col)

    # Tiny copper rivets along lid rim and pitched hip seams
    for rx in (7, 11, 20, 24):
        px(img, rx, 14, cop[5] if rx <= 12 else cop[4])
    px(img, 10, 11, cop[5])
    px(img, 21, 11, cop[4])

    # 3) Rigid steel/iron loop handle mounted atop the pitched copper lid (y in 1..9, x in 8..23)
    # Left and right riveted handle brackets on lid ridge (y in 7..9)
    for bx_start, is_left in ((8, True), (21, False)):
        rect(img, bx_start, 7, bx_start + 2, 9, stl[0])
        px(img, bx_start + 1, 7, stl[4] if is_left else stl[3])
        px(img, bx_start + 1, 8, stl[5] if is_left else stl[4])

    # Rigid vertical side posts (y in 2..6) leaving open transparent window x in 11..20, y in 4..6
    for y in range(2, 7):
        px(img, 8, y, stl[0])
        px(img, 9, y, stl[5] if y <= 4 else stl[4])
        px(img, 10, y, stl[0] if y >= 4 else stl[3])

        px(img, 21, y, stl[0] if y >= 4 else stl[2])
        px(img, 22, y, stl[3] if y <= 4 else stl[2])
        px(img, 23, y, stl[0])

    # Rigid horizontal top grip bar (y in 1..3, x in 9..22)
    hline(img, 9, 22, 1, stl[0])
    for x in range(9, 23):
        px(img, x, 2, stl[6] if x <= 13 else (stl[5] if x <= 18 else stl[4]))
    hline(img, 10, 21, 3, stl[0])
    px(img, 9, 3, stl[4])
    px(img, 10, 2, stl[6])
    px(img, 22, 3, stl[2])

    # 4) Broad brass clasp centered on the front (x in 13..18, y in 13..22)
    # Cast shadow of broad clasp on soot-blue iron body
    vline(img, 19, 16, 22, iron_b[0])
    hline(img, 14, 18, 23, iron_b[0])

    # Clasp outline and plates
    rect(img, 13, 13, 18, 21, brs[0])
    hline(img, 14, 17, 22, brs[0])

    # Upper lid mount plate (y = 14) and protruding brass hinge barrel (y = 15)
    px(img, 14, 14, brs[4])
    px(img, 15, 14, brs[4])
    px(img, 16, 14, brs[3])
    px(img, 17, 14, brs[2])

    px(img, 14, 15, brs[5])
    px(img, 15, 15, brs[5])
    px(img, 16, 15, brs[4])
    px(img, 17, 15, brs[3])

    # Hinge crease (y = 16)
    hline(img, 14, 17, 16, brs[1])

    # Broad lower brass hasp plate (y in 17..21)
    for y in range(17, 22):
        for x in range(14, 18):
            if y == 21:
                col = brs[2] if x <= 15 else brs[1]
            elif x == 14:
                col = brs[4]
            elif x <= 16:
                col = brs[3]
            else:
                col = brs[2]
            px(img, x, y, col)

    # Central raised brass turn-catch boss (x in 15..16, y in 18..19)
    px(img, 15, 18, brs[5])
    px(img, 16, 18, brs[4])
    px(img, 15, 19, brs[4])
    px(img, 16, 19, brs[1])
    px(img, 14, 17, brs[5])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-copper-bath-rockers", (32, 32), draw_copper_bath_rockers()),
        ("fa-forge-mitten-press", (32, 16), draw_forge_mitten_press()),
        ("fa-riveted-lunch-pail", (32, 32), draw_riveted_lunch_pail()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()