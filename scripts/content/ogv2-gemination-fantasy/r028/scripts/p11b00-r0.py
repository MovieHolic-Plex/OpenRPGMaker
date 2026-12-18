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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def bresenham_pts(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    cx, cy = x0, y0
    while True:
        pts.append((cx, cy))
        if cx == x1 and cy == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            cx += sx
        if e2 <= dx:
            err += dx
            cy += sy
    return pts


def draw_line_px(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for px, py in bresenham_pts(x0, y0, x1, y1):
        put_px(img, px, py, col)


def draw_wheel_5x5(img: Image.Image, cx: int, cy: int, bright: bool = True) -> None:
    """Draws a squat 5x5 flanged iron mine-cart wheel with a brass axle hub."""
    st = PAL["steel"]
    yl = PAL["yellow"]
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            px, py = cx + dx, cy + dy
            is_edge = (
                abs(dx) == 2
                or abs(dy) == 2
                or (abs(dx) == 1 and abs(dy) == 1 and (abs(dx) + abs(dy) == 2) and False)
            )
            # Check 4-neighborhood boundary of octagonal 5x5
            out = False
            for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                qx, qy = dx + ndx, dy + ndy
                if abs(qx) > 2 or abs(qy) > 2 or (abs(qx) == 2 and abs(qy) == 2):
                    out = True
                    break
            if out:
                put_px(img, px, py, st[0])
            else:
                if dx == 0 and dy == 0:
                    put_px(img, px, py, yl[3] if bright else yl[2])
                elif dx <= 0 and dy <= 0:
                    put_px(img, px, py, st[5] if bright else st[4])
                elif dx == -1 and dy == 1:
                    put_px(img, px, py, st[4] if bright else st[3])
                elif dx == 1 and dy == -1:
                    put_px(img, px, py, st[4] if bright else st[3])
                else:
                    put_px(img, px, py, st[2] if bright else st[1])


def draw_ore_chunk(
    img: Image.Image,
    cx: int,
    cy: int,
    rx: float,
    ry: float,
    glint: bool = False,
) -> None:
    """Draws an angular faceted grey ore lump outlined with concrete[0]."""
    cn = PAL["concrete"]
    mask: set[tuple[int, int]] = set()
    x_min, x_max = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
    y_min, y_max = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))
    for py in range(y_min, y_max + 1):
        for px in range(x_min, x_max + 1):
            nx = (px - cx) / max(rx, 0.8)
            ny = (py - cy) / max(ry, 0.8)
            # Octagonal/faceted norm
            d = 0.65 * (nx * nx + ny * ny) + 0.35 * max(abs(nx), abs(ny))
            if d <= 1.0:
                mask.add((px, py))

    for px, py in mask:
        is_border = any((px + dx, py + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            # Top-left border slightly softer dark concrete if tiny chunk, else concrete[0]
            put_px(img, px, py, cn[0])
        else:
            nx = (px - cx) / max(rx, 0.8)
            ny = (py - cy) / max(ry, 0.8)
            light = -0.75 * nx - 0.85 * ny
            if glint and light > 0.45:
                put_px(img, px, py, cn[6])
            elif light > 0.25:
                put_px(img, px, py, cn[5])
            elif light > -0.15:
                put_px(img, px, py, cn[4])
            elif light > -0.45:
                put_px(img, px, py, cn[3])
            else:
                put_px(img, px, py, cn[2])


def make_tipping_skip() -> Image.Image:
    """
    fa-dwarven-tipping-skip (48x32):
    Small mine tipping cart seen at a 3/4 angle on two steel rails over wooden ties,
    its V-shaped iron skip tub tilted to the right side spilling chunky grey ore onto
    the ground; four squat wheels and both rails clear; forged dark iron chassis (no red teeth).
    """
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wd = PAL["wood"]
    kw = PAL["kawara"]
    st = PAL["steel"]
    ib = PAL["ibushi"]
    ap = PAL["asphalt"]
    cn = PAL["concrete"]
    yl = PAL["yellow"]

    # 1. Ground contact shadows (opaque dark ramp pixels only)
    # Under cart undercarriage and sleepers
    draw.polygon([(5, 20), (19, 15), (30, 23), (16, 28)], fill=ap[1])
    draw.polygon([(8, 20), (19, 16), (27, 22), (16, 26)], fill=ap[0])
    # Under spilled grey ore mound on the right
    draw.polygon([(31, 22), (44, 20), (46, 25), (43, 28), (33, 28), (30, 25)], fill=ap[1])
    draw.polygon([(33, 23), (43, 22), (44, 26), (34, 27)], fill=ap[0])

    # 2. Five 3/4-angled wooden track sleepers (ties) perpendicular to rails
    # Left rail runs (2, 16) -> (21, 30); Right rail runs (13, 12) -> (32, 26)
    tie_ts = [0.07, 0.28, 0.50, 0.72, 0.92]
    for t in tie_ts:
        lx = round(2 + 19 * t)
        ly = round(16 + 14 * t)
        rx = round(13 + 19 * t)
        ry = round(12 + 14 * t)
        # Extend 2px outside each rail along cross vector (+11, -4) -> unit ~ (+2, -1)
        x0, y0 = lx - 2, ly + 1
        x1, y1 = rx + 2, ry - 1
        top_pts = bresenham_pts(x0, y0, x1, y1)
        # Front/bottom thickness + outline first
        for idx, (tx, ty) in enumerate(top_pts):
            put_px(img, tx, ty - 1, wd[0])
            put_px(img, tx, ty + 2, wd[0])
            put_px(img, tx, ty + 1, wd[2] if idx < len(top_pts) // 2 else wd[1])
            put_px(img, tx, ty, wd[5] if idx < len(top_pts) // 3 else (wd[4] if idx < 2 * len(top_pts) // 3 else wd[3]))
        # Cap ends with wood[0]
        put_px(img, x0 - 1, y0, wd[0])
        put_px(img, x0 - 1, y0 + 1, wd[0])
        put_px(img, x1 + 1, y1, wd[0])
        put_px(img, x1 + 1, y1 + 1, wd[0])

    # 3. Two clear steel rails on top of sleepers
    for (rx0, ry0, rx1, ry1) in ((13, 12, 32, 26), (2, 16, 21, 30)):
        rpts = bresenham_pts(rx0, ry0, rx1, ry1)
        for i, (px, py) in enumerate(rpts):
            # Dark rail base / web below
            put_px(img, px, py + 1, kw[0])
            # Upper-left dark crisp border where not already dark
            if (px, py - 1) not in rpts:
                put_px(img, px, py - 1, kw[0])
            # Bright metallic rail head
            in_cart_shadow = 5 <= i <= 14
            put_px(img, px, py, kw[5] if in_cart_shadow else (kw[7] if i % 4 == 1 else kw[6]))
        put_px(img, rx0 - 1, ry0, kw[0])
        put_px(img, rx1 + 1, ry1, kw[0])

    # 4. Back wheels (drawn before chassis so chassis rests over axles while wheels stay clear)
    draw_wheel_5x5(img, 19, 14, bright=False)  # Back-right wheel on right rail
    draw_wheel_5x5(img, 8, 18, bright=True)    # Back-left wheel on left rail

    # 5. Forged dark-iron chassis frame (ibushi ramp - zero red teeth shape)
    # Undercarriage platform connecting the four wheel positions
    chassis_top = [(8, 16), (19, 12), (26, 17), (15, 21)]
    draw.polygon(chassis_top, fill=ib[2], outline=ib[0])
    # Left chassis beam face (lit)
    draw.polygon([(8, 16), (15, 21), (15, 23), (8, 18)], fill=ib[3], outline=ib[0])
    # Front chassis beam face (shaded)
    draw.polygon([(15, 21), (26, 17), (26, 19), (15, 23)], fill=ib[1], outline=ib[0])
    draw_line_px(img, 9, 17, 14, 21, ib[4])
    draw_line_px(img, 16, 21, 25, 18, ib[2])

    # 6. Front squat wheels (clear on both rails!)
    draw_wheel_5x5(img, 26, 19, bright=True)   # Front-right wheel on right rail
    draw_wheel_5x5(img, 15, 23, bright=True)   # Front-left wheel on left rail

    # Solid forged-iron rocker pedestal bracket on front chassis beam
    draw.polygon([(18, 21), (19, 16), (22, 16), (23, 19)], fill=ib[2], outline=ib[0])
    put_px(img, 19, 18, ib[3])
    put_px(img, 19, 19, ib[3])
    put_px(img, 21, 18, ib[1])

    # 7. V-shaped iron skip tub tilted to the right side!
    # Key 3D vertices:
    # Back-top-left: (6, 2), Front-top-left: (13, 7)
    # Back-bottom-V: (13, 13), Front-bottom-V: (20, 18)
    # Back-top-right: (26, 6), Front-top-right: (33, 11)

    # 7a. Open 3/4 top trough interior (visible top plane ~38% of height)
    # Upper-back inner wall of tilted V-trough
    draw.polygon([(6, 2), (26, 6), (22, 14), (13, 10)], fill=st[1], outline=st[0])
    draw.polygon([(7, 3), (25, 6), (23, 10), (11, 7)], fill=st[2])
    # Deep V-crease shadow inside trough
    draw.polygon([(11, 8), (22, 11), (21, 15), (13, 11)], fill=ap[0])
    draw_line_px(img, 10, 7, 22, 11, ap[1])
    # Lower-right inner dumping chute wall sloping out to (26,6)-(33,11)
    draw.polygon([(14, 10), (26, 6), (33, 11), (20, 16)], fill=st[2], outline=st[0])
    draw.polygon([(17, 11), (26, 7), (31, 11), (20, 14)], fill=ap[2])

    # Interior reinforcing rib inside upper wall
    draw_line_px(img, 16, 4, 17, 10, st[1])
    draw_line_px(img, 17, 4, 18, 10, st[3])

    # Rolled top-back steel rim (6,2) -> (26,6)
    draw_line_px(img, 6, 2, 26, 6, st[0])
    draw_line_px(img, 7, 3, 25, 7, st[5])

    # 7b. Exterior left side wall of V-tub (facing top-left light!)
    left_wall = [(6, 2), (13, 7), (20, 18), (13, 13)]
    draw.polygon(left_wall, fill=st[4], outline=st[0])
    # Bright top-left lit band & rolled rim along (6,2)->(13,7)
    draw.polygon([(7, 3), (13, 7), (15, 11), (9, 7)], fill=st[5])
    draw_line_px(img, 7, 3, 12, 7, st[6])
    # Rivet highlights on exterior side wall
    put_px(img, 9, 5, st[6])
    put_px(img, 12, 10, st[6])
    put_px(img, 15, 14, st[5])

    # 7c. Ore chunks inside the lower half of the open V-trough tumbling toward right lip
    inside_ore = [
        (22, 9, 2.2, 1.7, False),
        (25, 8, 2.4, 1.8, True),
        (24, 11, 2.3, 1.8, False),
        (28, 9, 2.5, 1.9, True),
    ]
    for ox, oy, orx, ory, ogl in inside_ore:
        draw_ore_chunk(img, ox, oy, orx, ory, glint=ogl)

    # 7d. Front V-shaped end plate: unmistakable tilted V profile (13,7) -> (20,18) -> (33,11)
    front_v = [(13, 7), (20, 18), (33, 11)]
    draw.polygon(front_v, fill=st[3], outline=st[0])
    # Shade right half of front V-plate slightly darker for 3D volume
    draw.polygon([(20, 10), (32, 11), (20, 17)], fill=st[2])
    # Left half of front V-plate catches more top-left light
    draw.polygon([(14, 8), (21, 10), (20, 16)], fill=st[4])
    # Re-assert crisp V-plate outline and rolled top edge (13,7)->(33,11)
    draw_line_px(img, 13, 7, 20, 18, st[0])
    draw_line_px(img, 20, 18, 33, 11, st[0])
    draw_line_px(img, 13, 7, 33, 11, st[0])
    draw_line_px(img, 14, 8, 24, 9, st[5])
    draw_line_px(img, 24, 9, 31, 11, st[4])

    # Brass rocker trunnion pivot cap locking V-tub onto front pedestal at (20, 17)
    for dx, dy, col in (
        (-1, 0, ib[0]), (1, 0, ib[0]), (0, -1, ib[0]), (0, 1, ib[0]),
        (0, 0, yl[3]), (-1, -1, yl[4]),
    ):
        put_px(img, 20 + dx, 17 + dy, col)
    put_px(img, 19, 16, st[0])

    # 8. Cascade of chunky grey ore spilling OVER the tilted right rim onto the ground!
    # Ordered back-to-front / top-to-bottom so boulders overlap naturally
    spilling_ore = [
        # Pouring right over the dumping rim (27..33, 8..12)
        (29, 10, 2.3, 1.8, True),
        (32, 11, 2.2, 1.8, True),
        # Mid-air / tumbling cascade down-right
        (33, 14, 2.5, 2.0, True),
        (36, 16, 2.4, 1.9, False),
        # Ground ore pile beside the rails (x=32..46, y=17..27) - clear of wheels & rails!
        (39, 18, 3.0, 2.3, True),
        (35, 19, 2.8, 2.2, True),
        (43, 21, 2.8, 2.2, False),
        (38, 21, 3.2, 2.4, True),
        (34, 22, 2.6, 2.1, False),
        (41, 23, 3.0, 2.3, True),
        (44, 24, 2.3, 1.9, False),
        (37, 24, 2.8, 2.1, True),
    ]
    for ox, oy, orx, ory, ogl in spilling_ore:
        draw_ore_chunk(img, ox, oy, orx, ory, glint=ogl)

    # Small scattered grey ore pebbles at edge of spill pile
    for px, py in ((45, 26), (32, 25)):
        put_px(img, px, py, cn[0])
        put_px(img, px + 1, py, cn[0])
        put_px(img, px, py + 1, cn[0])
        put_px(img, px + 1, py + 1, cn[0])
        put_px(img, px, py, cn[4])

    return img


def eval_cog_mask(cx: float, cy: float, w: int, h: int) -> tuple[set[tuple[int, int]], dict[tuple[int, int], tuple[float, float, float]]]:
    """
    Computes a pixel-crisp 8-tooth large gear wheel mask with a clear hollow center hub
    in slight 3/4 perspective skew matching the angled chair backrest.
    """
    mask: set[tuple[int, int]] = set()
    coords: dict[tuple[int, int], tuple[float, float, float]] = {}
    n_teeth = 8
    for py in range(h):
        for px in range(w):
            dx_raw = px - cx
            # Slight 3/4 skew along backrest line (6,17)->(19,14) (slope ~ -0.21)
            uy = (py - cy) + 0.20 * dx_raw
            ux = dx_raw / 0.91
            r = math.hypot(ux, uy)

            # Hollow center hub hole (r < 2.05 -> transparent hole!)
            if r < 2.05:
                continue

            inside = False
            if r <= 6.45:
                inside = True
            elif r <= 9.05:
                for k in range(n_teeth):
                    ang = k * (2.0 * math.pi / n_teeth)
                    ca, sa = math.cos(ang), math.sin(ang)
                    tx = ux * ca + uy * sa
                    ty = -ux * sa + uy * ca
                    if 5.8 <= tx <= 8.95:
                        half_w = 1.66 - 0.08 * (tx - 5.8)
                        if abs(ty) <= half_w:
                            inside = True
                            break
            if inside:
                mask.add((px, py))
                coords[(px, py)] = (ux, uy, r)
    return mask, coords


def make_cog_back_chair() -> Image.Image:
    """
    fa-dwarven-cog-back-chair (32x32):
    Sturdy forged-iron chair seen at a 3/4 angle facing front-right with a flat brown
    leather seat (top clearly visible), four well-separated iron legs, and a backrest
    shaped as one large gear wheel with clear radial cog teeth and a hollow center hub.
    """
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    st = PAL["steel"]
    ib = PAL["ibushi"]
    wd = PAL["wood"]
    ap = PAL["asphalt"]

    # 1. Ground contact shadows under the four separated legs (opaque dark pixels only)
    foot_shadows = [
        (5, 27, 9, 28),    # Back-left foot shadow
        (19, 24, 23, 25),  # Back-right foot shadow
        (26, 28, 30, 29),  # Front-right foot shadow
        (13, 30, 18, 31),  # Front-left foot shadow
    ]
    for x0, y0, x1, y1 in foot_shadows:
        draw.rectangle([x0, y0, x1, y1], fill=ap[1])
        draw.rectangle([x0, y0, x1 - 1, y0], fill=ap[0])

    # 2. Back two iron legs & side stretchers (drawn behind seat)
    # Leg 1: Back-Left leg (x = 5..7, y = 17..27)
    for py in range(17, 28):
        put_px(img, 5, py, st[0])
        put_px(img, 6, py, st[4] if py < 25 else st[3])
        put_px(img, 7, py, st[0])
    # Flanged iron foot pad on Back-Left leg
    put_px(img, 4, 27, st[0])
    put_px(img, 5, 27, st[3])
    put_px(img, 6, 27, st[4])
    put_px(img, 7, 27, st[0])
    for fx in range(4, 8):
        put_px(img, fx, 28, st[0])

    # Leg 3: Back-Right leg (x = 19..21, y = 15..24) - sits clearly between FL (13..16) and FR (26..29)!
    for py in range(15, 25):
        put_px(img, 19, py, st[0])
        put_px(img, 20, py, st[1] if py < 19 else st[2])
        put_px(img, 21, py, st[0])
    put_px(img, 19, 24, st[0])
    put_px(img, 20, 24, st[3])
    put_px(img, 21, 24, st[2])
    put_px(img, 22, 24, st[0])
    for fx in range(19, 23):
        put_px(img, fx, 25, st[0])

    # Side iron stretcher bars connecting back legs to front legs (leaving middle gap open!)
    # Left stretcher: BL (7, 23) -> FL (13, 26)
    for px, py in bresenham_pts(7, 23, 13, 26):
        put_px(img, px, py - 1, st[0])
        put_px(img, px, py, st[3])
        put_px(img, px, py + 1, st[0])
    # Right stretcher: BR (21, 21) -> FR (26, 24)
    for px, py in bresenham_pts(21, 21, 26, 24):
        put_px(img, px, py - 1, st[0])
        put_px(img, px, py, st[2])
        put_px(img, px, py + 1, st[0])

    # 3. Large Gear Wheel Backrest (centered at cx=12.3, cy=9.4)
    # 3a. Back 3D thickness layer shifted by (-1, -1)
    front_mask, front_coords = eval_cog_mask(12.3, 9.4, w, h)
    back_mask = {(px - 1, py - 1) for (px, py) in front_mask if 0 <= px - 1 < w and 0 <= py - 1 < h}
    combined_gear = front_mask | back_mask

    for px, py in back_mask:
        if (px, py) in front_mask:
            continue
        is_outer = any((px + dx, py + dy) not in combined_gear for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            put_px(img, px, py, st[0])
        else:
            # Top-left 3D edge thickness catches top-left light; lower edge is shaded
            if px + py < 21:
                put_px(img, px, py, st[5])
            else:
                put_px(img, px, py, st[2])

    # 3b. Front face of the large gear wheel (with hollow center hub!)
    for (px, py), (ux, uy, r) in front_coords.items():
        is_border = any((px + dx, py + dy) not in front_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        light = (-0.72 * ux - 0.78 * uy) / max(r, 1.0)
        if is_border:
            # Dark steel outline around all outer teeth AND around the inner hollow hub hole
            put_px(img, px, py, st[0])
        else:
            if r < 3.65:
                # Raised iron hub collar framing the hollow center hole
                col = st[5] if light > 0.2 else (st[4] if light > -0.2 else st[2])
                put_px(img, px, py, col)
            elif r < 4.95:
                # Recessed inner gear web channel for clear 3D relief (no side-by-side face dots!)
                col = ib[2] if light > 0.1 else (ib[3] if light > -0.3 else ib[1])
                put_px(img, px, py, col)
            elif r <= 6.45:
                # Sturdy outer gear wheel ring
                col = st[5] if light > 0.35 else (st[4] if light > -0.1 else (st[3] if light > -0.45 else st[2]))
                put_px(img, px, py, col)
            else:
                # Radial square cog tooth cores
                col = st[6] if light > 0.55 else (st[5] if light > 0.1 else (st[4] if light > -0.35 else st[3]))
                put_px(img, px, py, col)

    # Sturdy iron backrest side brackets clamping gear base to seat corners
    # Left upright bracket at (5..7, 15..18)
    draw.rectangle([5, 15, 7, 18], fill=st[3], outline=st[0])
    put_px(img, 6, 16, st[5])
    # Right upright bracket at (18..20, 13..15)
    draw.rectangle([18, 13, 20, 15], fill=st[2], outline=st[0])
    put_px(img, 19, 14, st[4])

    # 4. Flat Leather Seat (top plane clearly visible in 3/4 view) + Iron Seat Apron
    # Seat corners: BL=(6, 17), BR=(19, 14), FR=(28, 18), FL=(15, 21)
    # 4a. Forged iron under-seat apron frame (2px deep below leather seat)
    draw.polygon([(6, 18), (15, 22), (15, 23), (6, 19)], fill=st[3], outline=st[0])
    draw.polygon([(15, 22), (28, 19), (28, 20), (15, 23)], fill=st[1], outline=st[0])
    draw_line_px(img, 7, 19, 14, 22, st[4])
    draw_line_px(img, 16, 22, 27, 19, st[2])

    # 4b. Flat brown saddle-leather seat top plane
    seat_poly = [(6, 17), (19, 14), (28, 18), (15, 21)]
    seat_temp = Image.new("L", (w, h), 0)
    ImageDraw.Draw(seat_temp).polygon(seat_poly, fill=255)
    seat_mask = {(px, py) for py in range(h) for px in range(w) if seat_temp.getpixel((px, py)) > 0}

    for px, py in seat_mask:
        is_edge = any((px + dx, py + dy) not in seat_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, px, py, wd[0])
        else:
            # Contact shadow right along backrest join line (6,17)->(19,14): y_back ~ 17 - 3*(px-6)/13
            y_back = 17.0 - 3.0 * (px - 6.0) / 13.0
            if py <= y_back + 1.15:
                put_px(img, px, py, wd[2])
            else:
                # Top-left directional lighting across flat leather seat
                # Front-left bevel highlight + smooth saddle leather gradient
                y_fl = 17.0 + 4.0 * (px - 6.0) / 9.0
                if abs(py - (y_fl - 1.0)) < 0.85 and 8 <= px <= 15:
                    put_px(img, px, py, wd[6])
                elif px + py < 35:
                    put_px(img, px, py, wd[5])
                elif px + py < 41:
                    put_px(img, px, py, wd[4])
                else:
                    put_px(img, px, py, wd[3])

    # Clean 1px leather front thickness lip between top leather outline and iron apron
    for px, py in bresenham_pts(7, 18, 15, 21):
        put_px(img, px, py, wd[3])
    for px, py in bresenham_pts(16, 21, 27, 18):
        put_px(img, px, py, wd[2])
    # Re-assert crisp outer leather dark outline around top perimeter
    draw_line_px(img, 6, 17, 19, 14, wd[0])
    draw_line_px(img, 19, 14, 28, 18, wd[0])
    draw_line_px(img, 6, 17, 15, 21, wd[0])
    draw_line_px(img, 15, 21, 28, 18, wd[0])
    # Re-highlight interior leather bevel above front outline so top plane stays wide and flat
    for px, py in bresenham_pts(8, 17, 15, 20):
        put_px(img, px, py, wd[6])
    for px, py in bresenham_pts(16, 20, 26, 18):
        put_px(img, px, py, wd[4])

    # 5. Front two sturdy iron legs (drawn in front of apron for grounded 3D depth)
    # Leg 2: Front-Left (nearest) leg (x = 13..16, y = 21..30)
    for py in range(21, 31):
        put_px(img, 13, py, st[0])
        put_px(img, 14, py, st[5] if py < 28 else st[4])
        put_px(img, 15, py, st[3] if py < 28 else st[2])
        put_px(img, 16, py, st[0])
    # Top knee bracket + bottom flanged foot on Front-Left leg
    draw_line_px(img, 13, 21, 16, 21, st[0])
    put_px(img, 14, 22, st[6])
    put_px(img, 12, 30, st[0])
    put_px(img, 13, 30, st[4])
    put_px(img, 14, 30, st[5])
    put_px(img, 15, 30, st[3])
    put_px(img, 16, 30, st[0])
    for fx in range(12, 17):
        put_px(img, fx, 31, st[0])

    # Leg 4: Front-Right leg (x = 26..29, y = 19..28)
    for py in range(19, 29):
        put_px(img, 26, py, st[0])
        put_px(img, 27, py, st[4] if py < 26 else st[3])
        put_px(img, 28, py, st[2] if py < 26 else st[1])
        put_px(img, 29, py, st[0])
    draw_line_px(img, 26, 19, 29, 19, st[0])
    put_px(img, 27, 20, st[5])
    put_px(img, 26, 28, st[0])
    put_px(img, 27, 28, st[4])
    put_px(img, 28, 28, st[3])
    put_px(img, 29, 28, st[2])
    put_px(img, 30, 28, st[0])
    for fx in range(26, 31):
        put_px(img, fx, 29, st[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-tipping-skip", (48, 32), make_tipping_skip()),
        ("fa-dwarven-cog-back-chair", (32, 32), make_cog_back_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()