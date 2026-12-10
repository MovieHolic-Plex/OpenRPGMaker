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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, rgba)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: palette violation {(r, g, b)} at ({x}, {y})")


def draw_bark_salt_cellar() -> Image.Image:
    """32x16: Wide oval birchbark box holding coarse white salt, fitted wooden lid propped against stitched front seam."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cream = RAMP["cream"]
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    floorwood = RAMP["floorwood"]
    white = RAMP["white"]
    coolwhite = RAMP["coolwhite"]
    ink = RAMP["ink"]
    pavement = RAMP["pavement"]

    # 1. Soft opaque contact shadow under oval birchbark box & propped lid
    for x in range(4, 29):
        put(img, x, 14, pavement[0])
    for x in range(7, 27):
        put(img, x, 14, ink[0])
    for x in range(8, 19):
        put(img, x, 15, pavement[0])
    for x in range(19, 28):
        put(img, x, 15, pavement[0])

    # 2. Wide oval birchbark box body (x=2..24, top opening centered at (13.0, 5.4), bottom at (13.0, 10.8))
    cx = 13.0
    rx_box = 11.2
    ry_top = 3.0
    cy_top = 5.4
    ry_bot = 3.3
    cy_bot = 10.8

    def in_etop(px: int, py: int) -> bool:
        return ((px - cx) / rx_box) ** 2 + ((py - cy_top) / ry_top) ** 2 <= 1.0

    def in_ebot(px: int, py: int) -> bool:
        return ((px - cx) / rx_box) ** 2 + ((py - cy_bot) / ry_bot) ** 2 <= 1.0

    def in_box(px: int, py: int) -> bool:
        if in_etop(px, py) or in_ebot(px, py):
            return True
        if 2 <= px <= 24 and 5 <= py <= 11:
            return abs(px - cx) <= rx_box
        return False

    for y in range(h):
        for x in range(w):
            if not in_box(x, y):
                continue
            is_edge = (
                not in_box(x - 1, y)
                or not in_box(x + 1, y)
                or not in_box(x, y - 1)
                or not in_box(x, y + 1)
            )
            if is_edge:
                put(img, x, y, cream[0])
            else:
                nx = (x - cx) / 11.0
                if nx < -0.55:
                    col = cream[4]
                elif nx < -0.10:
                    col = cream[6] if y <= 10 else cream[5]
                elif nx < 0.25:
                    col = cream[5] if y <= 10 else cream[4]
                elif nx < 0.60:
                    col = cream[3]
                else:
                    col = cream[2] if y <= 10 else cream[1]
                # Bottom fitted bark hoop band highlight/shade just inside base outline
                if not in_box(x, y + 2) and y >= 11:
                    col = cream[3] if nx < 0.1 else cream[1]
                put(img, x, y, col)

    # Birchbark horizontal lenticel dashes on front-left & front wall
    lenticels = [
        (5, 9, cream[2]), (6, 9, cream[2]),
        (4, 11, cream[1]), (5, 11, cream[2]),
        (8, 12, cream[2]), (9, 12, cream[2]), (10, 12, cream[3]),
        (7, 10, cream[3]), (8, 10, cream[3]),
    ]
    for lx, ly, lcol in lenticels:
        if in_box(lx, ly):
            put(img, lx, ly, lcol)

    # Wooden fitted top rim hoop around the oval opening
    for y in range(2, 10):
        for x in range(2, 25):
            d_outer = ((x - cx) / 10.6) ** 2 + ((y - cy_top) / 2.7) ** 2
            d_inner = ((x - cx) / 9.4) ** 2 + ((y - cy_top) / 2.0) ** 2
            if d_outer <= 1.0 and d_inner > 1.0:
                if y <= 4 and x < 15:
                    put(img, x, y, cedar[5])
                elif x < 14:
                    put(img, x, y, cedar[4])
                elif x < 19:
                    put(img, x, y, cedar[3])
                else:
                    put(img, x, y, cedar[2])
            elif abs(d_outer - 1.0) < 0.16 and y >= 7:
                # Front outer rim crease separating rim hoop from bark wall
                put(img, x, y, cream[1] if x < 15 else cream[0])

    # Stitched vertical bark overlap seam on the front face (x=12..14, y=9..13)
    for sy in range(9, 14):
        put(img, 12, sy, cream[6])  # bright overlapping bark flap edge
        put(img, 13, sy, cream[0])  # vertical seam shadow crease
    # Three distinct spruce-root cross-stitches binding the front seam
    for sy in (9, 11, 13):
        put(img, 12, sy, wood[3])
        put(img, 13, sy, wood[0])
        put(img, 14, sy, wood[2])

    # 3. Mound of coarse white salt heaped inside and rising above the oval opening
    crag_offsets = {6: 1, 9: 0, 10: 1, 13: 0, 16: 1, 19: 1}
    salt_mask = set()
    for x in range(4, 22):
        dx = (x - 12.8) / 9.2
        if abs(dx) <= 1.0:
            arc_top = int(round(5.0 - 4.1 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            top_y = max(1, arc_top + crag_offsets.get(x, 0))
            if x in (11, 12, 13, 14):
                top_y = 1
            dx_in = (x - cx) / 9.4
            bot_y = int(round(cy_top + 1.9 * math.sqrt(max(0.0, 1.0 - min(1.0, dx_in * dx_in)))))
            for y in range(top_y, bot_y + 1):
                salt_mask.add((x, y))

    for (x, y) in salt_mask:
        exposed_top = (x, y - 1) not in salt_mask and not in_box(x, y - 1)
        exposed_side = ((x - 1, y) not in salt_mask and not in_box(x - 1, y)) or (
            (x + 1, y) not in salt_mask and not in_box(x + 1, y)
        )
        if exposed_top or exposed_side:
            # Outline salt mound with darkest shades of white/coolwhite ramps
            put(img, x, y, white[0] if x <= 13 else coolwhite[0])
        else:
            if x <= 11 and y <= 5:
                col = white[6]
            elif x <= 14 and y <= 6:
                col = white[5]
            elif x <= 17:
                col = white[4]
            else:
                col = coolwhite[3] if y <= 5 else coolwhite[2]
            put(img, x, y, col)

    # Coarse crystalline salt facets (paired sparkle highlight + grain facet shadow)
    crystal_facets = [
        (7, 4, white[6]), (8, 4, coolwhite[3]),
        (10, 3, white[6]), (11, 3, coolwhite[3]),
        (12, 2, white[6]), (13, 2, white[6]), (14, 3, coolwhite[3]),
        (9, 6, white[6]), (10, 6, white[3]),
        (13, 5, white[6]), (14, 5, coolwhite[2]),
        (16, 4, white[6]), (17, 5, coolwhite[2]),
        (15, 6, white[5]), (16, 6, coolwhite[1]),
        (18, 6, white[5]), (19, 6, coolwhite[1]),
    ]
    for fx, fy, fcol in crystal_facets:
        if (fx, fy) in salt_mask:
            put(img, fx, fy, fcol)

    # 4. Fitted oval wooden lid propped against the front-right of the stitched seam (x=14..29, y=5..14)
    # Cast shadow of leaning lid onto right flank of birchbark box
    for sy in range(8, 14):
        for sx in (15, 16):
            if in_box(sx, sy):
                put(img, sx, sy, cream[0] if sx == 15 else cream[1])

    lid_cx, lid_cy = 22.4, 10.1
    ang = math.radians(21.0)
    ca, sa = math.cos(ang), math.sin(ang)
    ru, rv = 7.1, 3.9

    def lid_dist(px: float, py: float, ox: float = 0.0, oy: float = 0.0) -> float:
        dx = px - (lid_cx + ox)
        dy = py - (lid_cy + oy)
        u = dx * ca + dy * sa
        v = -dx * sa + dy * ca
        return (u / ru) ** 2 + (v / rv) ** 2

    # Back/inner fitted plug rim lip shifted (-0.7, -0.8)
    plug_mask = set()
    face_mask = set()
    for y in range(4, 15):
        for x in range(14, 31):
            if lid_dist(x, y, 0.0, 0.0) <= 1.0:
                face_mask.add((x, y))
            elif lid_dist(x, y, -0.7, -0.8) <= 0.96:
                plug_mask.add((x, y))

    for (x, y) in plug_mask:
        is_edge = any((x + dx, y + dy) not in plug_mask and (x + dx, y + dy) not in face_mask
                      for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, floorwood[0])
        else:
            put(img, x, y, cedar[6] if x < 23 else floorwood[4])

    for (x, y) in face_mask:
        is_edge = any((x + dx, y + dy) not in face_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, floorwood[0])
        else:
            dx = x - lid_cx
            dy = y - lid_cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            light_val = -0.65 * (u / ru) - 0.75 * (v / rv)
            grain = int(round(v * 1.8)) % 3 == 0
            if light_val > 0.35:
                col = floorwood[5] if not grain else floorwood[4]
            elif light_val > -0.05:
                col = floorwood[4] if not grain else floorwood[3]
            elif light_val > -0.45:
                col = floorwood[3] if not grain else floorwood[2]
            else:
                col = floorwood[2] if not grain else floorwood[1]
            put(img, x, y, col)

    # Small wooden handle knob centered on the propped lid
    put(img, 21, 9, cedar[6])
    put(img, 22, 9, floorwood[5])
    put(img, 21, 10, floorwood[4])
    put(img, 22, 10, floorwood[2])
    put(img, 23, 10, floorwood[0])
    put(img, 22, 11, floorwood[0])
    put(img, 23, 11, floorwood[1])

    return img


def draw_hound_training_tunnel() -> Image.Image:
    """48x32: Short hollow barrel lying on two fixed skids, both ends open, daylight visible through wide circular mouth."""
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cedar = RAMP["cedar"]
    wood = RAMP["wood"]
    darkwood = RAMP["darkwood"]
    steel = RAMP["steel"]
    glass = RAMP["glass"]
    coolwhite = RAMP["coolwhite"]
    white = RAMP["white"]
    cream = RAMP["cream"]
    ink = RAMP["ink"]
    pavement = RAMP["pavement"]

    # 1. Soft opaque contact shadow under the two fixed skids and barrel base
    for x in range(4, 44):
        if 4 <= x <= 13 or 34 <= x <= 43 or 13 <= x <= 34:
            put(img, x, 29, ink[0])
    for x in range(5, 43):
        if 5 <= x <= 12 or 35 <= x <= 42 or 15 <= x <= 32:
            put(img, x, 30, pavement[0])
    put(img, 3, 29, pavement[0])
    put(img, 44, 29, pavement[0])

    # 2. Two heavy fixed timber skids (left skid x=4..11, right skid x=36..43, y=11..28) + lower cross-tie
    fill_rect(img, 11, 26, 36, 28, darkwood[0])
    fill_rect(img, 12, 27, 35, 27, darkwood[2])

    def draw_skid(x0: int, x1: int, is_left: bool) -> None:
        # Outer darkwood[0] outline
        fill_rect(img, x0, 11, x1, 28, darkwood[0])
        # 3/4 Top plane of skid (y=12..23)
        for y in range(12, 24):
            for x in range(x0 + 1, x1):
                if is_left:
                    if x <= x0 + 2:
                        col = wood[4] if y % 5 != 0 else darkwood[4]
                    elif x <= x0 + 4:
                        col = darkwood[5] if (x + y) % 6 != 0 else darkwood[4]
                    else:
                        col = darkwood[3]
                else:
                    # Inner edge next to barrel receives barrel shadow
                    if x <= x0 + 2:
                        col = darkwood[2] if y < 21 else darkwood[3]
                    elif x <= x0 + 4:
                        col = darkwood[5] if y % 5 != 0 else darkwood[4]
                    else:
                        col = darkwood[4]
                put(img, x, y, col)
        # Front top bevel edge (y=23)
        for x in range(x0 + 1, x1):
            if is_left or x >= x0 + 2:
                put(img, x, 23, wood[5] if is_left else darkwood[5])
        # Front squared end-grain face of skid (y=24..27)
        for y in range(24, 28):
            for x in range(x0 + 1, x1):
                if y == 24:
                    col = darkwood[4] if x < (x0 + x1) // 2 else darkwood[3]
                elif y in (25, 26):
                    col = darkwood[3] if x < (x0 + x1) // 2 else darkwood[2]
                else:
                    col = darkwood[1]
                put(img, x, y, col)
        # Iron bolt head on front face of each fixed skid
        bx = (x0 + x1) // 2
        put(img, bx, 25, steel[5])
        put(img, bx + 1, 25, steel[3])
        put(img, bx, 26, steel[1])

    draw_skid(4, 11, True)
    draw_skid(36, 43, False)

    # 3. Short hollow barrel parameterized in 3/4 depth (t=0 back end -> t=1 front circular mouth)
    cx = 23.5
    best_t: dict[tuple[int, int], float] = {}
    slice_params: dict[tuple[int, int], tuple[float, float, float]] = {}

    steps = 80
    for s in range(steps + 1):
        t = s / float(steps)
        cy = 10.8 + 7.7 * t
        bilge = 0.75 * (4.0 * t * (1.0 - t))
        rx = 12.1 + 1.1 * t + bilge
        ry = 9.8 + 1.2 * t + bilge * 0.85
        for y in range(1, 31):
            for x in range(9, 39):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0:
                    best_t[(x, y)] = t
                    slice_params[(x, y)] = (cy, rx, ry)

    barrel_mask = set(best_t.keys())

    # Render outer barrel body (top plane staves, bilge flanks, and two riveted steel hoops)
    for (x, y) in barrel_mask:
        t = best_t[(x, y)]
        if t >= 0.999:
            continue  # Front mouth rim & hollow interior handled next
        is_outer_edge = any((x + dx, y + dy) not in barrel_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        cy, rx, ry = slice_params[(x, y)]
        phi = math.atan2((y - cy) / ry, (x - cx) / rx)  # radians around barrel

        in_rear_hoop = 0.14 <= t <= 0.28
        in_front_hoop = 0.72 <= t <= 0.87

        if in_rear_hoop or in_front_hoop:
            if is_outer_edge or abs(t - 0.14) < 0.02 or abs(t - 0.28) < 0.02 or abs(t - 0.72) < 0.02:
                put(img, x, y, steel[0])
            else:
                # Top-left lighting on steel barrel hoop
                nx = (x - cx) / rx
                if nx < -0.35:
                    col = steel[5]
                elif nx < 0.15:
                    col = steel[4]
                elif nx < 0.55:
                    col = steel[3]
                else:
                    col = steel[1]
                # Specular rivets along center of hoop
                if (0.19 <= t <= 0.23 or 0.78 <= t <= 0.82) and x in (15, 20, 26, 31) and y <= 14:
                    col = steel[6] if x < 24 else steel[4]
                put(img, x, y, col)
        else:
            if is_outer_edge:
                put(img, x, y, cedar[0])
            else:
                # Longitudinal barrel stave seams
                stave_idx = (phi + math.pi) / (2.0 * math.pi) * 16.0
                is_seam = abs(stave_idx - round(stave_idx)) < 0.085
                nx = (x - cx) / rx
                if is_seam:
                    col = cedar[1] if nx < 0.2 else cedar[0]
                else:
                    if nx < -0.55:
                        col = cedar[4] if y > 13 else cedar[5]
                    elif nx < -0.10:
                        col = cedar[6] if y <= 6 else cedar[5]
                    elif nx < 0.30:
                        col = cedar[4]
                    elif nx < 0.65:
                        col = cedar[2]
                    else:
                        col = cedar[1]
                put(img, x, y, col)

    # Wooden cradle chocks & bolted steel mounting brackets clamping barrel firmly to the two fixed skids
    for y in range(21, 27):
        # Left wooden chock wedge
        lx_end = 10 + (y - 21)
        for x in range(8, lx_end + 1):
            if x == 8 or y == 26 or x == lx_end:
                put(img, x, y, darkwood[0])
            else:
                put(img, x, y, darkwood[5] if y <= 23 else darkwood[3])
        # Right wooden chock wedge
        rx_start = 37 - (y - 21)
        for x in range(rx_start, 40):
            if x == 39 or y == 26 or x == rx_start:
                put(img, x, y, darkwood[0])
            else:
                put(img, x, y, darkwood[4] if y <= 23 else darkwood[2])

    # Bolted steel L-brackets fixing barrel sides to skids
    for bx0, bx1, rivet_x in ((8, 11, 9), (36, 39, 38)):
        fill_rect(img, bx0, 19, bx1, 22, steel[0])
        for y in range(20, 22):
            for x in range(bx0 + 1, bx1):
                put(img, x, y, steel[4] if bx0 < 20 else steel[2])
        put(img, rivet_x, 20, steel[6] if bx0 < 20 else steel[4])

    # 4. Wide circular front mouth rim + hollow interior + daylight through open rear end
    cy_f, rx_f, ry_f = 18.5, 13.2, 11.0
    rx_in, ry_in = 10.4, 8.7
    cy_b_in, rx_b_in, ry_b_in = 10.9, 9.5, 7.9

    front_mask = {(x, y) for (x, y), t in best_t.items() if t >= 0.999}
    inner_mask = {
        (x, y)
        for (x, y) in front_mask
        if ((x - cx) / rx_in) ** 2 + ((y - cy_f) / ry_in) ** 2 <= 1.0
    }

    # Wooden stave front mouth rim
    for (x, y) in front_mask - inner_mask:
        is_outer = any((x + dx, y + dy) not in barrel_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        is_inner = any((x + dx, y + dy) in inner_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        phi = math.atan2((y - cy_f) / ry_f, (x - cx) / rx_f)
        if is_outer:
            put(img, x, y, cedar[0])
        elif is_inner:
            # Top-left inner overhang is dark; bottom-right inner lip catches top-left light
            if y < cy_f - 1 and x < cx + 4:
                put(img, x, y, cedar[0])
            elif y > cy_f + 2:
                put(img, x, y, cedar[5] if x < cx + 3 else cedar[4])
            else:
                put(img, x, y, cedar[2])
        else:
            stave_idx = (phi + math.pi) / (2.0 * math.pi) * 16.0
            if abs(stave_idx - round(stave_idx)) < 0.08:
                put(img, x, y, cedar[1])
            else:
                if x < cx - 2 and y < cy_f + 3:
                    put(img, x, y, cedar[5])
                elif x < cx + 4 and y < cy_f:
                    put(img, x, y, cedar[4])
                elif y > cy_f + 4 and x < cx:
                    put(img, x, y, cedar[4])
                else:
                    put(img, x, y, cedar[2] if x > cx + 4 else cedar[3])

    # Hollow interior & bright daylight visible straight through the open back mouth
    for (x, y) in inner_mask:
        d_back = ((x - cx) / rx_b_in) ** 2 + ((y - cy_b_in) / ry_b_in) ** 2
        d_front = ((x - cx) / rx_in) ** 2 + ((y - cy_f) / ry_in) ** 2

        if d_back < 0.86:
            # Unobstructed line of sight out the open rear end: bright outdoor daylight!
            if y <= 11:
                col = glass[4] if y == 10 else glass[5]
            elif y <= 13:
                col = glass[6]
            elif y <= 16:
                col = white[6] if (18 <= x <= 29 and y >= 15) else coolwhite[5]
            else:
                col = cream[6] if y == 17 else cream[5]
            put(img, x, y, col)
        elif d_back <= 1.03:
            # Rear circular open rim silhouette framing the daylight
            put(img, x, y, cedar[3] if y >= 16 else wood[1])
        else:
            # Concave wooden interior staves of the hollow barrel
            if y <= 15:
                put(img, x, y, wood[0] if x < cx else wood[1])
            else:
                phi_in = math.atan2(y - cy_b_in, x - cx)
                stave_in = (phi_in / math.pi) * 14.0
                is_groove = abs(stave_in - round(stave_in)) < 0.11
                if is_groove:
                    col = wood[1] if y >= 21 else wood[0]
                else:
                    # Top-left light enters both open ends onto the lower-center/right concave floor
                    near_exit = d_back < 1.28 or d_front > 0.78
                    if x < 18:
                        col = wood[1] if not near_exit else wood[2]
                    elif 20 <= x <= 30 and near_exit:
                        col = cedar[2] if y >= 23 else wood[4]
                    elif 19 <= x <= 31:
                        col = wood[3]
                    else:
                        col = wood[2]
                put(img, x, y, col)

    return img


def draw_paddle_headboard_bed() -> Image.Image:
    """48x32: Three broad paddle blades form headboard of short pine bed with moss-green cover and two squared log feet."""
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cedar = RAMP["cedar"]
    floorwood = RAMP["floorwood"]
    wood = RAMP["wood"]
    kinari = RAMP["kinari"]
    moss = RAMP["moss"]
    ink = RAMP["ink"]
    pavement = RAMP["pavement"]

    # 1. Soft opaque contact shadow under the two squared log feet & recessed under-bed floor shadow
    for x in range(5, 13):
        put(img, x, 30, ink[0])
    put(img, 4, 30, pavement[0])
    put(img, 13, 30, pavement[0])
    for x in range(6, 12):
        put(img, x, 31, pavement[0])

    for x in range(35, 43):
        put(img, x, 30, ink[0])
    put(img, 34, 30, pavement[0])
    put(img, 43, 30, pavement[0])
    for x in range(36, 42):
        put(img, x, 31, pavement[0])

    # Soft floor shadow under raised bed rail (leaving y=28 open air gap between the two squared log feet)
    for x in range(14, 34):
        put(img, x, 29, pavement[0])

    # 2. Blond pine headboard corner posts & horizontal mounting crossbar (x=5..42, y=8..15)
    # Left headboard post (x=5..7)
    fill_rect(img, 5, 8, 7, 16, cedar[0])
    put(img, 6, 8, cedar[6])
    for y in range(9, 16):
        put(img, 6, y, cedar[5] if y <= 12 else cedar[4])

    # Right headboard post (x=40..42)
    fill_rect(img, 40, 8, 42, 16, cedar[0])
    put(img, 41, 8, cedar[5])
    for y in range(9, 16):
        put(img, 41, y, cedar[3] if y <= 12 else cedar[2])

    # Horizontal pine headboard mounting rail (x=7..40, y=10..14)
    fill_rect(img, 7, 10, 40, 14, cedar[0])
    for x in range(8, 40):
        put(img, x, 11, cedar[6] if x < 24 else cedar[5])
        put(img, x, 12, cedar[4] if x < 26 else cedar[3])
        put(img, x, 13, cedar[3] if x < 26 else cedar[2])

    # 3. Three broad paddle blades forming the headboard (left x=8..16, center x=19..28, right x=31..39)
    def draw_paddle_blade(x0: int, width: int, top_y: int) -> None:
        x1 = x0 + width - 1
        mid_l = x0 + (width - 1) // 2
        mid_r = x0 + width // 2

        # Row-by-row paddle silhouette: rounded crest -> broad blade -> tapered throat -> cylindrical shaft
        rows: list[tuple[int, int, int]] = []
        if width == 9:
            rows.append((top_y, x0 + 2, x1 - 2))        # crest tip (5px)
            rows.append((top_y + 1, x0 + 1, x1 - 1))    # upper shoulder (7px)
            for ry in range(top_y + 2, top_y + 6):
                rows.append((ry, x0, x1))               # broad blade belly (9px)
            rows.append((top_y + 6, x0 + 1, x1 - 1))    # lower shoulder taper (7px)
            rows.append((top_y + 7, x0 + 2, x1 - 2))    # paddle throat taper (5px)
            for ry in range(top_y + 8, 14):
                rows.append((ry, x0 + 3, x1 - 3))       # cylindrical paddle shaft (3px)
        else:
            # 10px wide center focal paddle
            rows.append((top_y, x0 + 2, x1 - 2))        # crest tip (6px)
            rows.append((top_y + 1, x0 + 1, x1 - 1))    # upper shoulder (8px)
            for ry in range(top_y + 2, top_y + 7):
                rows.append((ry, x0, x1))               # broad blade belly (10px)
            rows.append((top_y + 7, x0 + 1, x1 - 1))    # lower shoulder taper (8px)
            rows.append((top_y + 8, x0 + 2, x1 - 2))    # paddle throat taper (6px)
            for ry in range(top_y + 9, 14):
                rows.append((ry, x0 + 3, x1 - 3))       # cylindrical paddle shaft (4px)

        p_mask = {(x, ry) for (ry, lx, rx) in rows for x in range(lx, rx + 1)}

        for (ry, lx, rx) in rows:
            span = rx - lx + 1
            for x in range(lx, rx + 1):
                is_edge = (
                    (x - 1, ry) not in p_mask
                    or (x + 1, ry) not in p_mask
                    or (x, ry - 1) not in p_mask
                    or (ry == 13)
                )
                if is_edge:
                    put(img, x, ry, floorwood[0])
                elif span <= 4:
                    # Cylindrical paddle shaft clamped onto pine crossbar
                    if ry == 12:
                        put(img, x, ry, wood[1])  # mortise dowel pin / strap on rail
                    else:
                        put(img, x, ry, cedar[6] if x <= mid_l else floorwood[3])
                else:
                    # Broad cambered paddle blade with central spine ridge & tip stripe
                    is_stripe = ry == top_y + 2
                    if x == lx + 1:
                        col = cedar[6] if not is_stripe else floorwood[3]
                    elif x == mid_l:
                        # Raised central paddle spine highlight
                        col = cedar[6] if not is_stripe else floorwood[4]
                    elif x == mid_r and width == 10:
                        # Shaded right slope of central spine ridge
                        col = floorwood[2] if not is_stripe else floorwood[1]
                    elif x == mid_l + 1 and width == 9:
                        col = floorwood[2] if not is_stripe else floorwood[1]
                    elif x < mid_l:
                        col = floorwood[5] if not is_stripe else floorwood[2]
                    elif x == rx - 1:
                        col = floorwood[2] if not is_stripe else floorwood[1]
                    else:
                        col = floorwood[3] if not is_stripe else floorwood[1]
                    put(img, x, ry, col)

    draw_paddle_blade(8, 9, 2)
    draw_paddle_blade(19, 10, 1)
    draw_paddle_blade(31, 9, 2)

    # 4. Two plump cabin pillows resting at the head of the short pine bed (y=13..16)
    def draw_pillow(px0: int, px1: int) -> None:
        for y in range(13, 17):
            for x in range(px0, px1 + 1):
                if (x in (px0, px1) and y == 13):
                    continue
                is_edge = (
                    y == 13
                    or x == px0
                    or x == px1
                    or (y == 14 and x in (px0, px1))
                )
                if is_edge:
                    put(img, x, y, kinari[0])
                else:
                    if y == 14 and x < (px0 + px1) // 2 + 2:
                        put(img, x, y, kinari[5])
                    elif x < (px0 + px1) // 2 + 3 and y <= 15:
                        put(img, x, y, kinari[4])
                    else:
                        put(img, x, y, kinari[2])

    draw_pillow(8, 22)
    draw_pillow(25, 39)

    # 5. Moss-green cover over the 3/4 top plane (y=15..22) and front overhang skirt (y=22..24)
    for y in range(15, 25):
        for x in range(6, 42):
            if y == 15 and x in (6, 41):
                continue
            # Outline of moss-green cover using moss[0]
            if x in (6, 41) or y == 15 or (y == 16 and x in (6, 41)) or y == 24:
                put(img, x, y, moss[0])
                continue

            # Turned-back top blanket cuff (y=16..17)
            if y == 16:
                col = moss[5] if x <= 27 else moss[4]
                put(img, x, y, col)
                continue
            if y == 17:
                col = moss[3] if x <= 28 else moss[2]
                if x in (11, 12, 19, 20):
                    col = moss[4]
                put(img, x, y, col)
                continue

            # Gentle woven quilt drape folds running front-to-back
            fold_crease = x in (15, 24, 33)
            fold_ridge = x in (16, 25, 34)

            if 18 <= y <= 21:
                # 3/4 Top plane of mattress cover (clearly visible top surface)
                if x <= 17:
                    col = moss[5] if (y <= 19 and 9 <= x <= 14) else moss[4]
                elif x <= 30:
                    col = moss[4] if y <= 19 else moss[3]
                else:
                    col = moss[3] if x <= 37 else moss[2]
                if fold_crease:
                    col = moss[3] if x < 26 else moss[2]
                elif fold_ridge and x < 35:
                    col = moss[5] if x < 20 else moss[4]
                put(img, x, y, col)
            elif y == 22:
                # Rounded front mattress roll catching top-left light
                if x <= 22:
                    col = moss[5] if 8 <= x <= 18 else moss[4]
                elif x <= 34:
                    col = moss[4] if x <= 27 else moss[3]
                else:
                    col = moss[2]
                if fold_crease:
                    col = moss[2]
                put(img, x, y, col)
            elif y == 23:
                # Front vertical draped skirt of moss-green cover
                if x <= 22:
                    col = moss[2]
                elif x <= 34:
                    col = moss[2] if x <= 28 else moss[1]
                else:
                    col = moss[1]
                if fold_crease:
                    col = moss[1]
                elif fold_ridge and x <= 26:
                    col = moss[3]
                put(img, x, y, col)

    # 6. Short blond pine front apron rail (x=12..35, y=25..27)
    fill_rect(img, 12, 25, 35, 27, cedar[0])
    for x in range(13, 35):
        # y=25 top pine rail face under blanket hem
        put(img, x, 25, cedar[5] if x <= 24 else cedar[4])
        # y=26 lower pine rail face with wood grain & wooden joinery pegs
        if x in (14, 33):
            put(img, x, 26, cedar[1])  # dowel pegs
        elif x in (19, 20, 27, 28):
            put(img, x, 26, cedar[3] if x < 24 else cedar[2])
        else:
            put(img, x, 26, cedar[4] if x <= 24 else cedar[3])

    # 7. Two chunky 3D squared log feet (left foot x=5..12, right foot x=35..42, y=23..29)
    def draw_squared_log_foot(fx0: int, fx1: int, is_left_foot: bool) -> None:
        fill_rect(img, fx0, 23, fx1, 29, cedar[0])
        # 3/4 Top square-cut ledge cap (y=24) projecting slightly at the front corners
        for x in range(fx0 + 1, fx1):
            if is_left_foot:
                put(img, x, 24, cedar[6] if x <= fx0 + 4 else cedar[5])
            else:
                put(img, x, 24, cedar[5] if x <= fx0 + 4 else cedar[4])

        # Front square-hewn pine log end face (fx0+1 .. fx0+4, y=25..28)
        for y in range(25, 29):
            for x in range(fx0 + 1, fx0 + 5):
                base = cedar[5] if (is_left_foot and y <= 26) else cedar[4]
                if not is_left_foot and y >= 27:
                    base = cedar[3]
                put(img, x, y, base)

        # Hewn log growth-ring arcs & natural heartwood check on the square front face
        put(img, fx0 + 3, 25, cedar[2])  # timber check split
        put(img, fx0 + 2, 26, cedar[6] if is_left_foot else cedar[5])
        put(img, fx0 + 3, 26, cedar[3])
        put(img, fx0 + 2, 27, cedar[3])
        put(img, fx0 + 4, 27, cedar[3] if is_left_foot else cedar[2])
        put(img, fx0 + 3, 28, cedar[2])

        # Crisp vertical block corner ridge (fx0+5) + darker shaded right side plane (fx0+6)
        for y in range(25, 29):
            put(img, fx0 + 5, y, cedar[4] if is_left_foot else cedar[3])
            put(img, fx0 + 6, y, cedar[2] if (is_left_foot and y <= 26) else cedar[1])

    draw_squared_log_foot(5, 12, True)
    draw_squared_log_foot(35, 42, False)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bark-salt-cellar", (32, 16), draw_bark_salt_cellar()),
        ("fa-hound-training-tunnel", (48, 32), draw_hound_training_tunnel()),
        ("fa-paddle-headboard-bed", (48, 32), draw_paddle_headboard_bed()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()