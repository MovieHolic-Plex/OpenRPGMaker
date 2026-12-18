import math
import os
import pathlib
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def clamp_int(v: int, lo: int, hi: int) -> int:
    return lo if v < lo else (hi if v > hi else v)


def is_edge(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def draw_contact_shadow(
    px, cx: float, cy: float, rx: float, ry: float, shade_inner, shade_outer
) -> None:
    for y in range(32):
        for x in range(32):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                px[x, y] = shade_inner if d < 0.58 else shade_outer


def draw_bun(px, cx: float, cy: float, rx: float, ry: float) -> None:
    white = PAL["white"]
    mask: set[tuple[int, int]] = set()
    for y in range(32):
        for x in range(32):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                mask.add((x, y))

    for x, y in mask:
        if is_edge(mask, x, y):
            px[x, y] = white[0]
            continue
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
        dot = -0.52 * nx - 0.58 * ny + 0.63 * nz
        if dot > 0.78:
            idx = 6
        elif dot > 0.58:
            idx = 5
        elif dot > 0.34:
            idx = 4
        elif dot > 0.10:
            idx = 3
        elif dot > -0.18:
            idx = 2
        else:
            idx = 1
        # Subtle top steamed-bun dimple
        if abs(x - round(cx)) <= 0 and abs(y - round(cy - 1.2)) <= 0:
            idx = max(3, idx - 2)
        px[x, y] = white[idx]


def make_crescent_bread_basket() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    straw = PAL["straw"]
    asphalt = PAL["asphalt"]

    # Ground contact shadow underneath the rounded belly
    draw_contact_shadow(px, 16.0, 28.2, 8.8, 1.9, asphalt[0], asphalt[1])

    # Analytical curves for the 3/4 crescent willow basket
    y_back_map: dict[int, int] = {}
    y_front_map: dict[int, int] = {}
    y_bot_map: dict[int, int] = {}

    for x in range(2, 30):
        u = (x - 15.5) / 13.5
        ybk = int(math.floor(11.8 - 7.8 * (u * u) + 0.5))
        yfr = int(math.floor(19.2 - 15.2 * (u * u) + 0.5))
        ybt = int(math.floor(27.5 - 22.0 * (abs(u) ** 2.08) + 0.5))
        if x in (2, 29):
            ybk, yfr, ybt = 4, 4, 5
        elif x in (3, 28):
            ybk = min(ybk, 4)
            ybt = max(ybt, 9)
        y_back_map[x] = ybk
        y_front_map[x] = max(ybk, yfr)
        y_bot_map[x] = max(y_front_map[x] + 1, ybt)

    # 1. Back rim and hollow interior of the willow crescent
    full_mask: set[tuple[int, int]] = set()
    hollow_mask: set[tuple[int, int]] = set()
    for x in range(2, 30):
        for y in range(y_back_map[x], y_bot_map[x] + 1):
            if 0 <= y < 32:
                full_mask.add((x, y))
        for y in range(y_back_map[x], y_front_map[x] + 1):
            if 0 <= y < 32:
                hollow_mask.add((x, y))

    for x, y in hollow_mask:
        if is_edge(full_mask, x, y):
            px[x, y] = straw[0]
            continue
        dy_from_back = y - y_back_map[x]
        if dy_from_back == 1:
            # Braided upper back rim of the basket
            twist = (x + y) % 2
            if x < 18:
                px[x, y] = straw[5] if twist == 0 else straw[4]
            else:
                px[x, y] = straw[4] if twist == 0 else straw[3]
        else:
            # Concave woven interior: right inner horn catches top-left light
            rib = (x + y) % 3 == 0
            if x >= 21:
                idx = 3 if rib else 2
            elif x >= 14:
                idx = 2 if rib else 1
            else:
                idx = 1 if rib else 0
            if y >= y_front_map[x] - 1 and 7 <= x <= 24:
                idx = min(idx, 1)
            px[x, y] = straw[idx]

    # 2. Three plump round white buns nestled in the hollow below the rising tips
    draw_bun(px, 10.2, 13.3, 4.2, 3.8)
    draw_bun(px, 20.8, 13.3, 4.2, 3.8)
    draw_bun(px, 15.5, 14.7, 4.5, 4.0)

    # 3. Front woven willow wall, braided rim, and rising pointed horn ends
    front_mask: set[tuple[int, int]] = set()
    for x in range(2, 30):
        for y in range(y_front_map[x], y_bot_map[x] + 1):
            if 0 <= y < 32:
                front_mask.add((x, y))

    for x, y in front_mask:
        if is_edge(full_mask, x, y):
            px[x, y] = straw[0]
            continue

        dy_rim = y - y_front_map[x]
        u = (x - 15.5) / 13.5
        span = max(1, y_bot_map[x] - y_front_map[x])
        vy = dy_rim / span

        if dy_rim == 0:
            # Crisp rim separation over buns in center; woven crease up the pointed ends
            if 6 <= x <= 25:
                px[x, y] = straw[0]
            else:
                px[x, y] = straw[3] if x < 16 else straw[2]
        elif dy_rim in (1, 2) and y < y_bot_map[x] - 1:
            # Thick braided willow rim cord sweeping from tip to tip
            braid = (x + dy_rim) % 2 == 0
            base = 5 if u < -0.15 else (4 if u < 0.45 else 3)
            idx = clamp_int(base - (0 if braid else 1), 1, 5)
            px[x, y] = straw[idx]
        else:
            # 3D top-left lighting across curved basket belly + over/under wicker weave
            light = 0.62 - 0.36 * u - 0.42 * vy
            course = (y - y_front_map[x]) % 2
            weave_over = ((x + 2 * course) % 4) in (0, 1)
            rib_shift = 0.14 if weave_over else -0.12
            val = light + rib_shift
            if val > 0.68:
                idx = 5
            elif val > 0.48:
                idx = 4
            elif val > 0.28:
                idx = 3
            elif val > 0.10:
                idx = 2
            else:
                idx = 1
            px[x, y] = straw[idx]

    # Reinforce binding wraps near the two pointed woven ends
    for bx, by_list in ((4, (6, 7)), (5, (8, 9)), (27, (6, 7)), (26, (8, 9))):
        for by in by_list:
            if (bx, by) in full_mask and not is_edge(full_mask, bx, by):
                draw.point((bx, by), fill=straw[4] if bx < 16 else straw[3])

    return img


def make_stone_lotus_bud_seat() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    rng = random.Random(31415)

    pink = PAL["pink"]
    kinari = PAL["kinari"]
    stone = PAL["stone"]
    asphalt = PAL["asphalt"]

    # Ground contact shadow
    draw_contact_shadow(px, 16.0, 28.8, 9.2, 1.8, asphalt[0], asphalt[1])

    # Low carved temple stone plinth ring at base
    plinth_mask: set[tuple[int, int]] = set()
    for y in range(24, 30):
        for x in range(7, 25):
            if ((x - 15.5) / 8.2) ** 2 + ((y - 26.8) / 2.1) ** 2 <= 1.0:
                plinth_mask.add((x, y))
    for x, y in plinth_mask:
        if is_edge(plinth_mask, x, y):
            px[x, y] = stone[0]
        else:
            u = (x - 15.5) / 8.2
            idx = 4 if u < -0.35 else (3 if u < 0.15 else (2 if u < 0.55 else 1))
            px[x, y] = stone[idx]

    def granite_speckle(base_idx: int, x: int, y: int) -> tuple[int, int, int, int]:
        r = rng.random()
        if r < 0.09:
            return kinari[4] if base_idx >= 3 else kinari[2]
        if r < 0.17:
            return pink[clamp_int(base_idx + 1, 1, 5)]
        if r < 0.24:
            return pink[clamp_int(base_idx - 1, 1, 5)]
        return pink[base_idx]

    # 1. Two pointed pink granite petals rising behind the seat
    def draw_back_petal(apex_x: float, is_left: bool) -> None:
        p_mask: set[tuple[int, int]] = set()
        for y in range(2, 17):
            t = (y - 2.0) / 14.0
            if is_left:
                xl = apex_x - 6.4 * (t ** 0.72)
                xr = apex_x + 6.6 * (t ** 0.82)
            else:
                xl = apex_x - 6.6 * (t ** 0.82)
                xr = apex_x + 6.4 * (t ** 0.72)
            for x in range(3, 29):
                if xl <= x <= xr:
                    p_mask.add((x, y))

        for x, y in sorted(p_mask):
            if is_edge(p_mask, x, y):
                px[x, y] = pink[0]
                continue
            # Thick beveled granite rim vs scooped inner petal face
            near_left = (x - 2, y) not in p_mask
            near_right = (x + 2, y) not in p_mask
            near_top = (x, y - 2) not in p_mask
            if near_left or (near_top and x <= apex_x):
                idx = 5 if y < 10 else 4
            elif near_right:
                idx = 3 if is_left else 2
            else:
                # Concave inner petal face + subtle central stone spine
                if abs(x - apex_x) < 0.65:
                    idx = 4 if is_left else 3
                elif x < apex_x:
                    idx = 2
                else:
                    idx = 3
            px[x, y] = granite_speckle(idx, x, y)

    draw_back_petal(21.0, is_left=False)
    draw_back_petal(10.0, is_left=True)

    # 2. Sculpted outer lotus bud walls cupping the left and right sides of the seat
    cup_mask: set[tuple[int, int]] = set()
    for y in range(12, 27):
        for x in range(4, 28):
            d = ((x - 15.5) / 11.6) ** 2 + ((y - 17.8) / 8.8) ** 2
            if d <= 1.0 and y >= 13:
                cup_mask.add((x, y))

    for x, y in sorted(cup_mask):
        if is_edge(cup_mask, x, y):
            if y == 13 and 6 <= x <= 25:
                continue
            px[x, y] = pink[0]
            continue
        u = (x - 15.5) / 11.6
        v = (y - 17.8) / 8.8
        light = 0.52 - 0.45 * u - 0.25 * v
        idx = 4 if light > 0.62 else (3 if light > 0.36 else (2 if light > 0.12 else 1))
        px[x, y] = granite_speckle(idx, x, y)

    # 3. Flat circular pink granite seat (3/4 top plane)
    seat_mask: set[tuple[int, int]] = set()
    scx, scy, srx, sry = 15.5, 14.6, 9.6, 4.3
    for y in range(9, 21):
        for x in range(5, 27):
            if ((x - scx) / srx) ** 2 + ((y - scy) / sry) ** 2 <= 1.0:
                seat_mask.add((x, y))

    for x, y in sorted(seat_mask):
        nx = (x - scx) / srx
        ny = (y - scy) / sry
        r2 = nx * nx + ny * ny
        if is_edge(seat_mask, x, y):
            px[x, y] = pink[0] if (ny < -0.15 or abs(nx) > 0.88) else pink[1]
            continue
        # Beveled front rim of the circular seat
        if ny > 0.58 and r2 > 0.62:
            idx = 5 if nx < -0.15 else (4 if nx < 0.35 else 3)
            px[x, y] = pink[idx]
            continue
        # Flat horizontal top surface with incised circular medallion ring
        r = math.sqrt(r2)
        base = 4 if (nx + ny) < -0.15 else 3
        if (nx + ny) < -0.65:
            base = 5
        if 0.48 <= r <= 0.60:
            # Incised stone groove: shadow on top-left arc, highlight on bottom-right arc
            idx = 2 if (nx + ny) < 0.0 else 5
            px[x, y] = pink[idx]
        else:
            px[x, y] = granite_speckle(base, x, y)

    # 4. One low folded petal sweeping across the front below the seat
    lower_petal_mask: set[tuple[int, int]] = set()
    for y in range(18, 28):
        for x in range(5, 27):
            u = (x - 15.5) / 10.4
            if abs(u) <= 1.0:
                y_top = 18.4 + 1.1 * (u * u)
                y_bot = 26.6 - 5.2 * (u * u)
                if y_top <= y <= y_bot:
                    lower_petal_mask.add((x, y))

    for x, y in sorted(lower_petal_mask):
        u = (x - 15.5) / 10.4
        y_top_i = int(math.ceil(18.4 + 1.1 * (u * u)))
        if is_edge(lower_petal_mask, x, y):
            px[x, y] = pink[1] if (y == y_top_i and abs(u) < 0.82) else pink[0]
            continue
        # Define the outward-folded upper flap pointing down at front center
        y_flap_tip = 24.6 - 5.2 * (abs(u) ** 1.25)
        if y == y_top_i + 1:
            # Bright top-lit rollover fold ridge
            idx = 5 if u < 0.15 else (4 if u < 0.60 else 3)
            px[x, y] = pink[idx]
        elif y <= y_flap_tip:
            # Outward-folded triangular/curved petal flap face
            if abs(x - 15.5) < 0.6:
                idx = 4
            elif x < 15.5:
                idx = 4 if u > -0.55 else 3
            else:
                idx = 3 if u < 0.45 else 2
            px[x, y] = granite_speckle(idx, x, y)
        elif y <= y_flap_tip + 1.15:
            # Crisp dark cast shadow directly beneath the folded petal flap
            px[x, y] = pink[0] if abs(u) < 0.45 else pink[1]
        else:
            # Rounded lower belly of the front petal under the fold
            idx = 3 if u < -0.15 else (2 if u < 0.40 else 1)
            px[x, y] = granite_speckle(idx, x, y)

    return img


def make_seedpod_incense_burner() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    cha = PAL["cha"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Ground contact shadow connecting under the three feet and suspended belly
    draw_contact_shadow(px, 15.8, 28.8, 8.8, 1.9, asphalt[0], asphalt[1])

    # 1. Wide 8-pointed star-shaped poppy lid tipped back at the top
    lcx, lcy, lrx, lry = 15.5, 8.0, 11.2, 6.4
    lid_face: set[tuple[int, int]] = set()
    ray_info: dict[tuple[int, int], tuple[float, float]] = {}

    for y in range(1, 16):
        for x in range(3, 29):
            ux = (x - lcx) / lrx
            uy = (y - lcy) / lry
            rn = math.hypot(ux, uy)
            theta = math.atan2(uy, ux)
            tri = 1.0 - abs((((8.0 * (theta + math.pi / 2.0)) / math.pi + 1.0) % 2.0) - 1.0)
            r_lim = 0.68 + 0.32 * (tri ** 0.65)
            if rn <= r_lim:
                lid_face.add((x, y))
                ray_info[(x, y)] = (rn, tri)

    # 1px cast-bronze thickness extruded below/behind the tilted star disk
    lid_thick: set[tuple[int, int]] = set(lid_face)
    for x, y in lid_face:
        if y + 1 < 32:
            lid_thick.add((x, y + 1))

    for x, y in lid_thick:
        if (x, y) not in lid_face:
            px[x, y] = cha[0] if is_edge(lid_thick, x, y) else cha[1]

    for x, y in lid_face:
        if is_edge(lid_face, x, y):
            px[x, y] = cha[0]
            continue
        rn, tri = ray_info[(x, y)]
        ux = (x - lcx) / lrx
        uy = (y - lcy) / lry
        if rn <= 0.23:
            # Central raised poppy-crown boss on the lid
            dot = -0.55 * (ux / 0.23) - 0.55 * (uy / 0.23)
            idx = 7 if dot > 0.35 else (6 if dot > 0.0 else (4 if dot > -0.35 else 2))
        else:
            # Radial star ridges running out to each point + top-left metallic sheen
            base_light = 0.56 - 0.34 * ux - 0.32 * uy
            ridge_boost = 0.22 if tri > 0.68 else (-0.12 if tri < 0.30 else 0.04)
            val = base_light + ridge_boost
            if val > 0.82:
                idx = 7
            elif val > 0.66:
                idx = 6
            elif val > 0.48:
                idx = 5
            elif val > 0.32:
                idx = 4
            elif val > 0.16:
                idx = 3
            else:
                idx = 2
        px[x, y] = cha[idx]

    # Helper to draw a short sturdy cast-bronze tripod foot
    def draw_foot(x0: int, x1: int, y0: int, y1: int, light_bias: int) -> None:
        f_mask: set[tuple[int, int]] = set()
        for fy in range(y0, y1 + 1):
            for fx in range(x0, x1 + 1):
                if fy == y1 and fx in (x0, x1):
                    continue
                f_mask.add((fx, fy))
        for fx, fy in f_mask:
            if is_edge(f_mask, fx, fy) and fy > y0:
                px[fx, fy] = cha[0]
            else:
                rel = (fx - x0) / max(1, (x1 - x0))
                shade = (5 if rel < 0.45 else 3) + light_bias
                if fy >= y1 - 1:
                    shade -= 1
                px[fx, fy] = cha[clamp_int(shade, 1, 6)]

    # Back/side pair of short tripod feet
    draw_foot(7, 10, 24, 28, light_bias=1)
    draw_foot(21, 24, 24, 28, light_bias=-1)

    # 2. Plump round ribbed poppy-seedpod bronze body
    bcx, bcy, brx, bry = 15.5, 19.8, 9.6, 6.4
    body_mask: set[tuple[int, int]] = set()
    for y in range(13, 27):
        for x in range(5, 27):
            if ((x - bcx) / brx) ** 2 + ((y - bcy) / bry) ** 2 <= 1.0:
                body_mask.add((x, y))

    for x, y in body_mask:
        if is_edge(body_mask, x, y):
            px[x, y] = cha[0]
            continue
        nx = (x - bcx) / brx
        ny = (y - bcy) / bry
        nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
        # Subtle vertical poppy-capsule ribs + metallic specular & bounce light
        rib = 0.08 * math.cos(nx * 11.0)
        dot = -0.60 * nx - 0.56 * ny + 0.57 * nz + rib
        spec = (-0.48 * nx - 0.48 * ny + 0.73 * nz)
        if spec > 0.90 and nx < -0.1:
            idx = 7
        elif dot > 0.66:
            idx = 6
        elif dot > 0.44:
            idx = 5
        elif dot > 0.20:
            idx = 4
        elif dot > -0.04:
            idx = 3
        elif dot > -0.28:
            idx = 2
        else:
            # Subtle metallic bounce highlight near the shaded lower-right edge
            r_edge = nx * nx + ny * ny
            idx = 3 if (r_edge > 0.68 and nx > 0.25 and ny > 0.20) else 1
        px[x, y] = cha[idx]

    # Front-center short tripod foot (slightly closer/lower in 3/4 view)
    draw_foot(14, 17, 24, 29, light_bias=0)

    # 3. Cast-bronze mouth rim collar & dark hollow opening
    mcx, mcy, mrx, mry = 15.5, 13.8, 7.6, 2.9
    mouth_mask: set[tuple[int, int]] = set()
    for y in range(10, 18):
        for x in range(7, 25):
            if ((x - mcx) / mrx) ** 2 + ((y - mcy) / mry) ** 2 <= 1.0:
                mouth_mask.add((x, y))

    for x, y in mouth_mask:
        ux = (x - mcx) / mrx
        uy = (y - mcy) / mry
        rn = math.hypot(ux, uy)
        if is_edge(mouth_mask, x, y):
            px[x, y] = cha[0]
        elif rn >= 0.68:
            # Metallic bronze collar lip surrounding the opening
            if ux < -0.25 and uy < 0.35:
                idx = 7
            elif ux < 0.20:
                idx = 6 if uy > 0.0 else 5
            elif ux < 0.58:
                idx = 4
            else:
                idx = 3 if uy > 0.0 else 2
            px[x, y] = cha[idx]
        else:
            # Deep dark opening into the hollow incense burner
            if uy < -0.18 and ux > 0.12:
                px[x, y] = ink[2]
            elif uy < 0.05 and ux > -0.10:
                px[x, y] = ink[1]
            else:
                px[x, y] = ink[0]

    # Small bronze hinge lug linking the tipped-back poppy lid to the back rim
    for hx in (15, 16):
        px[hx, 11] = cha[6] if hx == 15 else cha[4]
        px[hx, 10] = cha[5] if hx == 15 else cha[3]

    return img


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")

    px = img.load()
    opaque_count = 0
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-temple-crescent-bread-basket": make_crescent_bread_basket(),
        "fa-temple-stone-lotus-bud-seat": make_stone_lotus_bud_seat(),
        "fa-temple-seedpod-incense-burner": make_seedpod_incense_burner(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()