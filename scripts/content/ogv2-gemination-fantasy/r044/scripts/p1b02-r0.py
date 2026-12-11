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


P: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in P.values() for c in cols
}


def new_layer(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    ix, iy = int(x), int(y)
    if 0 <= ix < w and 0 <= iy < h:
        img.putpixel((ix, iy), col)


def fill_ellipse(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    col: tuple[int, int, int, int],
) -> None:
    w, h = img.size
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        dy = (y - cy) / ry if ry > 0 else 0.0
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx if rx > 0 else 0.0
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), col)


def composite(dst: Image.Image, src: Image.Image) -> None:
    w, h = dst.size
    sdata = src.load()
    ddata = dst.load()
    for y in range(h):
        for x in range(w):
            c = sdata[x, y]
            if c[3] == 255:
                ddata[x, y] = c


def outline_4(
    layer: Image.Image,
    outline_col: tuple[int, int, int, int],
    inner_hub: tuple[float, float, float] | None = None,
    hub_col: tuple[int, int, int, int] | None = None,
) -> Image.Image:
    w, h = layer.size
    out = layer.copy()
    src = layer.load()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                adj = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] == 255:
                        adj = True
                        break
                if adj:
                    col = outline_col
                    if inner_hub is not None and hub_col is not None:
                        hx, hy, hr = inner_hub
                        if (x - hx) ** 2 + (y - hy) ** 2 <= hr * hr:
                            col = hub_col
                    dst[x, y] = col
    return out


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Pixel {idx} has non-binary alpha {a}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"Pixel {idx} RGB {(r, g, b)} not in locked palette")


# ---------------------------------------------------------------------------
# SPRITE 1: fa-oasis-split-date-palm (48x48)
# ---------------------------------------------------------------------------
def draw_palm_frond(
    layer: Image.Image,
    x0: float,
    y0: float,
    angle_deg: float,
    length: float,
    droop: float,
    pinna_len: float,
    c_spine: tuple[int, int, int, int],
    c_light: tuple[int, int, int, int],
    c_mid: tuple[int, int, int, int],
    c_dark: tuple[int, int, int, int],
) -> None:
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    steps = max(12, int(length * 3))
    spine_pts: list[tuple[float, float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        sx = x0 + ca * length * t
        sy = y0 + sa * length * t + droop * (t ** 1.85)
        spine_pts.append((sx, sy, t))

    # Draw hanging feathery leaflets (pinnae) first
    for i in range(2, steps, 2):
        sx, sy, t = spine_pts[i]
        plen = pinna_len * math.sin(math.pi * (0.15 + 0.78 * t))
        if plen < 1.0:
            continue
        # Leaflets hang downward and slightly outward along the frond direction
        out_dx = 0.45 * ca
        psteps = max(3, int(plen * 2.2))
        for j in range(1, psteps + 1):
            pt = j / psteps
            lx = sx + out_dx * plen * pt
            ly = sy + plen * pt
            col = c_light if pt < 0.38 else (c_mid if pt < 0.75 else c_dark)
            px(layer, round(lx), round(ly), col)
            # Upper/lateral fullness near mid-frond for 3/4 top-plane volume
            if 0.2 < t < 0.75 and j == 1:
                px(layer, round(sx - sa * 0.9), round(sy + ca * 0.4 - 0.6), c_light)

    # Draw crisp arching rachis/midrib on top
    for sx, sy, t in spine_pts:
        col = c_spine if t < 0.72 else c_mid
        px(layer, round(sx), round(sy), col)
        if t < 0.35:
            px(layer, round(sx), round(sy + 0.7), c_mid)


def build_split_date_palm() -> Image.Image:
    rng = random.Random(101)
    img = new_layer(48, 48)
    fol = P["foliage"]
    wd = P["wood"]
    cd = P["cedar"]
    org = P["orange"]
    yel = P["yellow"]

    # 1. Ground contact shadow (opaque dark ramp pixels)
    fill_ellipse(img, 24.0, 43.2, 11.5, 2.5, P["pavement"][0])
    fill_ellipse(img, 14.8, 43.6, 6.2, 1.8, P["pavement"][0])
    fill_ellipse(img, 33.2, 43.8, 6.2, 1.8, P["pavement"][0])
    fill_ellipse(img, 24.0, 42.8, 7.8, 1.8, P["soil"][0])

    # 2. Rearmost dark canopy fronds (sit behind upper trunk throats)
    rear_fronds = new_layer(48, 48)
    for cx, cy in ((14.0, 13.5), (34.0, 15.5)):
        for ang, ln, dr in (
            (-150, 8.5, 2.2),
            (-118, 8.0, 1.6),
            (-82, 7.8, 1.5),
            (-45, 8.2, 2.2),
            (158, 9.2, 4.5),
            (22, 9.2, 4.5),
        ):
            draw_palm_frond(
                rear_fronds, cx, cy, ang, ln, dr, 2.6,
                fol[3], fol[2], fol[2], fol[1],
            )
    composite(img, outline_4(rear_fronds, fol[0]))

    # 3. Ground-level split root bole and two outward-leaning diamond-scaled trunks
    trunks = new_layer(48, 48)

    # Shared swollen root collar splitting right at ground level (y = 39..42)
    fill_ellipse(trunks, 24.0, 41.2, 4.6, 2.1, wd[3])
    for rx, ry, rc in ((19, 42, wd[3]), (20, 42, cd[3]), (28, 42, wd[2]), (29, 42, wd[1])):
        px(trunks, rx, ry, rc)

    def draw_leaning_trunk(pts: list[tuple[float, float, float]], is_right: bool) -> None:
        steps = 48
        samples: list[tuple[float, float, float]] = []
        for i in range(steps + 1):
            t = i / steps
            # Quadratic Bezier interpolation through 3 control points
            (x0, y0, r0), (x1, y1, r1), (x2, y2, r2) = pts
            u = 1.0 - t
            cx = u * u * x0 + 2 * u * t * x1 + t * t * x2
            cy = u * u * y0 + 2 * u * t * y1 + t * t * y2
            cr = u * u * r0 + 2 * u * t * r1 + t * t * r2
            samples.append((cx, cy, cr))
            for dx_i in range(-5, 6):
                dx = dx_i * 0.5
                if abs(dx) <= cr:
                    nx = dx / max(0.5, cr)
                    if nx < -0.38:
                        col = cd[4] if not is_right else cd[3]
                    elif nx < 0.15:
                        col = wd[4]
                    elif nx < 0.58:
                        col = wd[3] if not is_right else wd[2]
                    else:
                        col = wd[2] if not is_right else wd[1]
                    px(trunks, round(cx + dx), round(cy), col)

        # Imbricated diamond leaf-scar scales along the trunk
        for idx in range(3, len(samples) - 2, 5):
            cx, cy, cr = samples[idx]
            iy = round(cy)
            ix = round(cx)
            # Dark chevron crease under scale
            px(trunks, ix - 1, iy + 1, wd[2])
            px(trunks, ix, iy + 1, wd[1])
            if cr >= 2.2:
                px(trunks, ix + 1, iy + 1, wd[1])
            # Bright top-left scale ridge
            px(trunks, ix - 1, iy, cd[4])
            px(trunks, ix, iy, cd[3])
            if cr >= 2.4 and not is_right:
                px(trunks, ix - 2, iy, cd[5])

    # Left outward-leaning trunk & Right outward-leaning trunk
    draw_leaning_trunk([(22.5, 41.0, 2.9), (17.2, 30.0, 2.3), (14.0, 17.0, 2.6)], False)
    draw_leaning_trunk([(25.5, 41.0, 2.8), (30.8, 31.0, 2.2), (34.0, 19.0, 2.5)], True)

    # Crisp split cleft right down to ground level
    px(trunks, 24, 38, wd[0])
    px(trunks, 24, 39, wd[1])
    px(trunks, 24, 40, wd[1])
    px(trunks, 24, 41, wd[2])

    # Fibrous dry petiole collars at top of each trunk
    for hx, hy in ((14, 17), (34, 19)):
        for dx in range(-2, 3):
            px(trunks, hx + dx, hy, P["straw"][2] if dx < 1 else P["straw"][1])
            px(trunks, hx + dx, hy - 1, P["straw"][3] if dx < 0 else P["straw"][2])

    composite(img, outline_4(trunks, wd[0]))

    # 4. Hanging golden-amber ripe date bunches under each crown
    dates = new_layer(48, 48)
    bunch_specs = [
        (10, 18, True), (18, 18, False),
        (30, 20, True), (38, 20, False),
    ]
    for bx, by, lit_left in bunch_specs:
        px(dates, bx + (1 if lit_left else -1), by - 1, yel[3])
        coords = [(0, 0), (1, 0), (-1, 1), (0, 1), (1, 1), (0, 2), (1, 2), (0, 3)]
        for ox, oy in coords:
            if ox <= 0 and oy <= 1 and lit_left:
                c = yel[4]
            elif ox + oy <= 1:
                c = org[4]
            elif oy <= 2 and ox <= 0:
                c = org[3]
            else:
                c = org[2]
            px(dates, bx + ox, by + oy, c)
    composite(img, outline_4(dates, org[0]))

    # 5. Mid-layer arching & drooping lateral green fronds
    mid_fronds = new_layer(48, 48)
    # Left compact crown (centered at 14, 13.5)
    left_mid = [
        (-168, 10.5, 4.8, fol[5], fol[4], fol[3], fol[2]),
        (172, 10.0, 5.6, fol[5], fol[4], fol[3], fol[2]),
        (-132, 9.0, 2.4, fol[6], fol[5], fol[4], fol[3]),
        (-58, 8.8, 2.5, fol[5], fol[4], fol[3], fol[2]),
        (-15, 9.5, 4.5, fol[4], fol[4], fol[3], fol[2]),
        (18, 9.0, 5.2, fol[4], fol[3], fol[3], fol[1]),
    ]
    for ang, ln, dr, cs, cl, cm, cd_col in left_mid:
        draw_palm_frond(mid_fronds, 14.0, 13.5, ang, ln, dr, 3.0, cs, cl, cm, cd_col)

    # Right compact crown (centered at 34, 15.5)
    right_mid = [
        (-165, 9.5, 4.5, fol[5], fol[4], fol[3], fol[2]),
        (165, 9.0, 5.0, fol[4], fol[4], fol[3], fol[2]),
        (-128, 8.8, 2.4, fol[5], fol[5], fol[4], fol[3]),
        (-52, 8.8, 2.5, fol[5], fol[4], fol[3], fol[2]),
        (-12, 10.2, 4.8, fol[4], fol[3], fol[3], fol[2]),
        (12, 10.0, 5.6, fol[4], fol[3], fol[2], fol[1]),
    ]
    for ang, ln, dr, cs, cl, cm, cd_col in right_mid:
        draw_palm_frond(mid_fronds, 34.0, 15.5, ang, ln, dr, 3.0, cs, cl, cm, cd_col)

    composite(img, outline_4(mid_fronds, fol[0]))

    # 6. Top-plane 3/4 rosette whorl & front-drooping fronds
    for cx, cy, is_r in ((14.0, 13.0, False), (34.0, 15.0, True)):
        top_layer = new_layer(48, 48)
        fill_ellipse(top_layer, cx, cy, 3.2, 2.2, fol[3] if is_r else fol[4])
        top_specs = [
            (-105, 6.8, 1.2, fol[6], fol[5], fol[4], fol[3]),
            (-75, 6.6, 1.3, fol[5], fol[5], fol[4], fol[3]),
            (-145, 7.6, 2.6, fol[6], fol[5], fol[4], fol[3]),
            (-32, 7.6, 2.8, fol[5], fol[4], fol[3], fol[2]),
            (132, 7.2, 4.2, fol[5], fol[4], fol[3], fol[2]),
            (92, 6.8, 4.4, fol[5] if not is_r else fol[4], fol[4], fol[3], fol[2]),
            (52, 7.2, 4.3, fol[4], fol[3], fol[3], fol[1]),
        ]
        for ang, ln, dr, cs, cl, cm, cd_col in top_specs:
            draw_palm_frond(top_layer, cx, cy, ang, ln, dr, 2.5, cs, cl, cm, cd_col)
        # Central sunlit rosette heart highlight (clearly marks 3/4 top plane)
        px(top_layer, round(cx - 1), round(cy - 1), fol[6])
        px(top_layer, round(cx), round(cy - 1), fol[5])
        px(top_layer, round(cx - 1), round(cy), fol[5])
        if rng.random() >= 0.0:
            px(top_layer, round(cx + 1), round(cy), fol[3])
        outlined_top = outline_4(top_layer, fol[0], inner_hub=(cx, cy, 4.5), hub_col=fol[1])
        composite(img, outlined_top)

    return img


# ---------------------------------------------------------------------------
# SPRITE 2: fa-strapped-copper-bathpans (32x32)
# ---------------------------------------------------------------------------
def build_strapped_copper_bathpans() -> Image.Image:
    img = new_layer(32, 32)
    wd = P["wood"]
    cd = P["cedar"]
    org = P["orange"]
    brk = P["brick"]
    nav = P["navy"]
    stl = P["steel"]

    # 1. Ground contact shadow
    fill_ellipse(img, 15.5, 29.0, 13.0, 1.8, P["pavement"][0])
    for x in range(4, 28):
        px(img, x, 29, P["ink"][0])
        if 5 <= x <= 26:
            px(img, x, 30, P["pavement"][0])

    # 2. Rear backrest bar of low wooden carrier (peeking behind the tilted tubs)
    back_carrier = new_layer(32, 32)
    for x in range(4, 28):
        px(back_carrier, x, 12, cd[3] if x < 16 else wd[4])
        px(back_carrier, x, 13, wd[3] if x < 16 else wd[2])
    composite(img, outline_4(back_carrier, wd[0]))

    # 3. Tub 1: Rear nested oval copper washtub (steeply angled in carrier)
    tub1 = new_layer(32, 32)
    cx1, cy1 = 15.5, 10.8
    for y in range(3, 19):
        for x in range(5, 27):
            dx = (x - cx1) / 10.2
            dy = (y - cy1) / 7.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Outer rolled copper rim vs recessed upper interior collar
                in_dx = (x - cx1) / 8.5
                in_dy = (y - (cy1 + 0.5)) / 6.0
                if in_dx * in_dx + in_dy * in_dy > 1.0:
                    if dx + dy < -0.45:
                        col = org[5]
                    elif dx < 0.15:
                        col = org[4]
                    elif dx < 0.65:
                        col = org[3]
                    else:
                        col = org[2]
                else:
                    # Recessed inner copper wall visible above front tub
                    if dx < -0.35:
                        col = org[2]
                    elif dx < 0.25:
                        col = org[1]
                    else:
                        col = brk[2]
                px(tub1, x, y, col)

    # Tub 1 copper loop ear-handles (left and right upper sides)
    for hy in (7, 8):
        px(tub1, 4, hy, org[4] if hy == 7 else org[3])
        px(tub1, 27, hy, org[3] if hy == 7 else org[2])

    composite(img, outline_4(tub1, org[0]))

    # 4. Tub 2: Front nested oval copper washtub (nested 4px forward/down in Tub 1)
    tub2 = new_layer(32, 32)
    cx2, cy2 = 15.5, 14.8

    # Lower rounded outer copper belly below front rim (tucking into carrier)
    for y in range(18, 25):
        for x in range(6, 26):
            bdx = (x - cx2) / 9.4
            bdy = (y - 17.5) / 6.8
            if bdx * bdx + bdy * bdy <= 1.0:
                if bdx < -0.35:
                    col = org[3]
                elif bdx < 0.2:
                    col = org[2]
                elif bdx < 0.6:
                    col = org[1]
                else:
                    col = brk[2]
                px(tub2, x, y, col)

    # Steeply angled oval rim and deep concave interior copper basin
    for y in range(7, 23):
        for x in range(5, 27):
            dx = (x - cx2) / 10.2
            dy = (y - cy2) / 7.8
            if dx * dx + dy * dy <= 1.0:
                in_dx = (x - cx2) / 8.4
                in_dy = (y - (cy2 + 0.2)) / 6.1
                if in_dx * in_dx + in_dy * in_dy > 1.0:
                    # Thick rolled oval copper rim
                    if dy < -0.15 and dx < 0.05:
                        col = org[5]
                    elif dx + dy < 0.05:
                        col = org[4]
                    elif dy > 0.55 and -0.45 < dx < 0.25:
                        col = org[4]  # Bottom rolled-rim catchlight
                    elif dx < 0.45:
                        col = org[3]
                    else:
                        col = org[2]
                else:
                    # Inside the tilted hollow copper basin
                    fl_dx = (x - (cx2 + 0.2)) / 6.7
                    fl_dy = (y - (cy2 + 1.1)) / 4.8
                    if fl_dx * fl_dx + fl_dy * fl_dy > 1.0:
                        # Steep inner upper/side basin wall overhang shadow
                        if dy < -0.1:
                            col = brk[1] if dx > -0.1 else brk[2]
                        elif dx < 0.0:
                            col = org[1]
                        else:
                            col = org[2]
                    else:
                        # Flat recessed oval copper floor with diagonal metallic sheen
                        band = fl_dx * 0.85 + fl_dy * 0.65
                        if -0.48 <= band <= -0.22:
                            col = org[5]
                        elif -0.72 <= band <= 0.05:
                            col = org[4]
                        elif band <= 0.48:
                            col = org[3]
                        else:
                            col = org[2]
                px(tub2, x, y, col)

    # Subtle inner oval floor crease for crisp 3D basin geometry
    for x in range(10, 22):
        px(tub2, x, 11, brk[2] if x >= 15 else org[1])

    # Tub 2 copper loop ear-handles (distinct second pair below Tub 1 handles)
    for hy in (11, 12):
        px(tub2, 4, hy, org[4] if hy == 11 else org[3])
        px(tub2, 27, hy, org[3] if hy == 11 else org[2])

    # Cast shadow on exposed front copper tub directly underneath the indigo strap
    for x in range(7, 25):
        sy = 20 if 10 <= x <= 21 else 19
        c_cur = tub2.getpixel((x, sy))
        if c_cur[3] == 255:
            px(tub2, x, sy, brk[1] if x > 14 else org[1])

    composite(img, outline_4(tub2, org[0]))

    # 5. Low wooden carrier (3/4 top-plane side cheeks, front posts, low base sill & feet)
    carrier = new_layer(32, 32)

    # Left wooden side cheek (x = 3..5, y = 14..27)
    for y in range(14, 17):  # 3/4 visible top plane of left carrier wall
        for x in range(3, 6):
            px(carrier, x, y, cd[5] if (x == 3 and y == 14) else (cd[4] if y < 16 else cd[3]))
    for y in range(17, 28):  # Front face of left post
        px(carrier, 3, y, wd[5] if y < 23 else wd[4])
        px(carrier, 4, y, wd[4] if y < 24 else wd[3])
        px(carrier, 5, y, wd[3] if y < 24 else wd[2])

    # Right wooden side cheek (x = 26..28, y = 14..27)
    for y in range(14, 17):  # 3/4 visible top plane of right carrier wall
        for x in range(26, 29):
            px(carrier, x, y, cd[4] if y == 14 else (cd[3] if x < 28 else wd[5]))
    for y in range(17, 28):  # Front face of right post (shaded side)
        px(carrier, 26, y, wd[3])
        px(carrier, 27, y, wd[2])
        px(carrier, 28, y, wd[1])

    # Low front wooden cradle sill (y = 25..27, x = 3..28) + short corner skid feet (y = 28)
    for x in range(3, 29):
        # 3/4 top edge of low front sill
        top_c = cd[4] if x < 12 else (cd[3] if x < 21 else wd[5])
        px(carrier, x, 25, top_c)
        # Wood plank front grain
        px(carrier, x, 26, wd[4] if x < 15 else (wd[3] if x < 24 else wd[2]))
        px(carrier, x, 27, wd[3] if x < 13 else (wd[2] if x < 23 else wd[1]))
    # Mortise/peg joinery accents & base skid feet
    px(carrier, 4, 26, wd[2])
    px(carrier, 27, 26, wd[1])
    for x in (4, 5, 6, 25, 26, 27):
        px(carrier, x, 28, wd[2] if x < 16 else wd[1])

    composite(img, outline_4(carrier, wd[0]))

    # 6. One broad indigo strap crossing the exposed front of the nested tubs
    strap = new_layer(32, 32)
    for x in range(4, 28):
        # Gentle 1px downward curve across the 3D round front of the tub
        y0 = 16 if 10 <= x <= 21 else 15
        if x < 11:
            c_top = nav[5] if (x % 2 == 0) else nav[4]
            c_mid = nav[3]
            c_bot = nav[2]
        elif x < 21:
            c_top = nav[4] if (x % 2 == 0) else nav[3]
            c_mid = nav[3] if x < 17 else nav[2]
            c_bot = nav[1]
        else:
            c_top = nav[3]
            c_mid = nav[2]
            c_bot = nav[1]
        px(strap, x, y0, c_top)
        px(strap, x, y0 + 1, c_mid)
        px(strap, x, y0 + 2, c_bot)

    composite(img, outline_4(strap, nav[0]))

    # Small steel anchor plates/rivets securing strap ends to wooden carrier posts
    clasps = new_layer(32, 32)
    for cy_off, c_l, c_r in ((15, stl[5], stl[4]), (16, stl[4], stl[3]), (17, stl[2], stl[1])):
        px(clasps, 4, cy_off, c_l)
        px(clasps, 27, cy_off, c_r)
    composite(img, outline_4(clasps, stl[0]))

    return img


# ---------------------------------------------------------------------------
# SPRITE 3: fa-dune-yucca (32x48)
# ---------------------------------------------------------------------------
def draw_yucca_blade(
    layer: Image.Image,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    half_w: float,
    c_lit: tuple[int, int, int, int],
    c_keel: tuple[int, int, int, int],
    c_shade: tuple[int, int, int, int],
    c_tip: tuple[int, int, int, int],
) -> None:
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy)
    if dist < 0.5:
        return
    ux, uy = dx / dist, dy / dist
    nx, ny = -uy, ux
    # Align normal so negative offset always faces top-left sunlight (-0.707, -0.707)
    if nx * (-0.707) + ny * (-0.707) < 0:
        nx, ny = -nx, -ny

    steps = max(8, int(dist * 3))
    for i in range(steps + 1):
        t = i / steps
        bx = x0 + dx * t
        by = y0 + dy * t
        w = half_w * (1.0 - (t ** 1.15))
        if t > 0.88:
            px(layer, round(bx), round(by), c_tip)
            continue
        k = max(1, int(math.ceil(w * 2.5)))
        for j in range(-k, k + 1):
            off = (j / k) * w if k > 0 else 0.0
            if abs(off) <= w + 0.15:
                if abs(off) < 0.36:
                    col = c_keel
                elif off > 0:
                    col = c_lit
                else:
                    col = c_shade
                px(layer, round(bx + nx * off), round(by + ny * off), col)


def draw_ivory_bell_flower(
    img: Image.Image,
    cx: int,
    y_top: int,
) -> None:
    crm = P["cream"]
    wht = P["white"]
    mos = P["moss"]
    yel = P["yellow"]

    # Bell body layer (7px wide plump bell dome flaring to 7px/9px with 1px cream[0] outline)
    bell = new_layer(32, 48)

    # Rows dy = 2..4: Plump 3/4 upper & mid ivory bell dome (x = cx-2 .. cx+2, 5px inner -> 7px outlined)
    for dy in (2, 3, 4):
        y = y_top + dy
        px(bell, cx - 2, y, wht[6] if dy <= 3 else crm[6])
        px(bell, cx - 1, y, crm[6] if dy == 2 else crm[5])
        px(bell, cx, y, crm[5] if dy == 2 else crm[4])
        px(bell, cx + 1, y, crm[3] if dy == 4 else crm[4])
        px(bell, cx + 2, y, crm[2] if dy >= 3 else crm[3])

    # Subtle vertical petal-overlap crease on bell body
    px(bell, cx - 1, y_top + 4, crm[4])
    px(bell, cx + 1, y_top + 3, crm[3])

    # Rows dy = 5..7: Flared bell skirt (x = cx-3 .. cx+3, 7px inner -> 9px outlined!)
    for dy in (5, 6, 7):
        y = y_top + dy
        px(bell, cx - 3, y, crm[6] if dy < 7 else crm[5])
        px(bell, cx - 2, y, crm[6] if dy == 5 else crm[5])
        px(bell, cx - 1, y, crm[5] if dy < 7 else crm[4])
        px(bell, cx, y, crm[4] if dy < 7 else crm[1])
        px(bell, cx + 1, y, crm[4] if dy == 5 else (crm[3] if dy == 6 else crm[1]))
        px(bell, cx + 2, y, crm[3] if dy == 5 else crm[2])
        px(bell, cx + 3, y, crm[2])

    # Row dy = 8: Scalloped flared petal tips & golden stamen peek inside dark bell mouth
    y8 = y_top + 8
    px(bell, cx - 3, y8, crm[5])
    px(bell, cx - 2, y8, crm[4])
    px(bell, cx - 1, y8, crm[1])
    px(bell, cx, y8, yel[4])      # Golden stamen clapper peeking inside bell
    px(bell, cx + 1, y8, crm[1])
    px(bell, cx + 2, y8, crm[2])
    px(bell, cx + 3, y8, crm[2])

    composite(img, outline_4(bell, crm[0]))

    # Rounded 3/4 top-plane green sepal/calyx cap clasping top of ivory bell
    cap = new_layer(32, 48)
    px(cap, cx - 1, y_top + 1, mos[4])
    px(cap, cx, y_top + 1, mos[3])
    px(cap, cx + 1, y_top + 1, mos[2])
    px(cap, cx - 2, y_top + 2, mos[4])
    px(cap, cx + 2, y_top + 2, mos[2])
    composite(img, outline_4(cap, mos[0]))


def build_dune_yucca() -> Image.Image:
    img = new_layer(32, 48)
    grn = P["green"]
    fol = P["foliage"]
    mid = P["midori"]
    mos = P["moss"]
    stw = P["straw"]

    # 1. Ground contact shadow
    fill_ellipse(img, 15.5, 43.8, 11.5, 2.3, P["pavement"][0])
    fill_ellipse(img, 15.5, 43.5, 8.2, 1.6, P["soil"][0])

    # 2. Dried golden-straw reflexed basal fiber fringe at ground level
    dry_skirt = new_layer(32, 48)
    for tx, ty in ((6, 42), (9, 43), (13, 44), (18, 44), (22, 43), (25, 42)):
        draw_yucca_blade(dry_skirt, 15.5, 39.0, tx, ty, 1.4, stw[3], stw[2], stw[1], stw[3])
    composite(img, outline_4(dry_skirt, stw[0]))

    # 3. Dense skirt of stiff green blades — Back/Upper 3/4 rosette ring (behind stalk)
    back_blades = new_layer(32, 48)
    fill_ellipse(back_blades, 15.5, 35.5, 7.8, 4.5, grn[1])
    back_tips = [
        (5, 29), (8, 26), (12, 25), (16, 25), (20, 25), (23, 26), (26, 29),
        (10, 28), (14, 27), (18, 27), (21, 28),
    ]
    for tx, ty in back_tips:
        is_left = tx <= 16
        draw_yucca_blade(
            back_blades, 15.5, 34.0, tx, ty, 1.7,
            grn[4] if is_left else grn[3],
            grn[3] if is_left else grn[2],
            grn[2] if is_left else grn[1],
            mid[6],
        )
    composite(img, outline_4(back_blades, grn[0]))

    # 4. Outer lateral & lower-skirt stiff sword blades (layered individually for sharp crevices)
    mid_ring_tips = [
        (3, 32, 1.8), (28, 32, 1.8),
        (3, 36, 1.9), (28, 36, 1.9),
        (4, 40, 1.8), (27, 40, 1.8),
        (7, 42, 1.8), (24, 42, 1.8),
        (11, 43, 1.8), (20, 43, 1.8),
        (15.5, 44, 1.9),
    ]
    for tx, ty, hw in mid_ring_tips:
        bl = new_layer(32, 48)
        is_left = tx <= 16
        draw_yucca_blade(
            bl, 15.5, 35.5, tx, ty, hw,
            grn[4] if is_left else grn[3],
            grn[5] if is_left else fol[4],
            grn[2] if is_left else grn[1],
            mid[6],
        )
        composite(img, outline_4(bl, grn[0], inner_hub=(15.5, 35.5, 4.2), hub_col=grn[1]))

    # 5. Tall central woody flower stalk + 3 overarching flower pedicels (drawn BEFORE front clasping blades)
    stalk = new_layer(32, 48)
    for y in range(6, 35):
        px(stalk, 15, y, mos[4] if y < 24 else mos[3])
        px(stalk, 16, y, mos[2] if y < 26 else mos[1])

    # Small clasping stem bracts along the tall stalk
    for by in (19, 24, 29):
        px(stalk, 14, by, stw[4])
        px(stalk, 15, by, stw[3])
        px(stalk, 16, by + 1, stw[2])

    # Three curved flower branches (pedicels) holding the three large ivory bells
    # Pedicel 1 -> top-center-left bell at (cx=13, y_top=3)
    for sx, sy, sc in ((15, 5, mos[4]), (14, 3, mos[4]), (13, 3, mos[3])):
        px(stalk, sx, sy, sc)
    # Pedicel 2 -> mid-right bell at (cx=23, y_top=8)
    for sx, sy, sc in (
        (17, 10, mos[3]), (18, 9, mos[4]), (19, 8, mos[4]),
        (20, 7, mos[4]), (21, 7, mos[3]), (22, 8, mos[3]), (23, 8, mos[2]),
    ):
        px(stalk, sx, sy, sc)
    # Pedicel 3 -> lower-left bell at (cx=8, y_top=13)
    for sx, sy, sc in (
        (14, 15, mos[4]), (13, 14, mos[4]), (12, 13, mos[4]),
        (11, 12, mos[4]), (10, 12, mos[3]), (9, 13, mos[3]), (8, 13, mos[3]),
    ):
        px(stalk, sx, sy, sc)

    composite(img, outline_4(stalk, mos[0]))

    # 6. Inner 3/4 top-plane crown blades clasping the front & sides of the stalk base
    front_crown_tips = [
        (6, 34, 1.6), (25, 34, 1.6),
        (7, 38, 1.7), (24, 38, 1.7),
        (10, 40, 1.7), (21, 40, 1.7),
        (13.5, 41, 1.7), (17.5, 41, 1.7),
    ]
    for tx, ty, hw in front_crown_tips:
        bl = new_layer(32, 48)
        is_left = tx <= 15.5
        draw_yucca_blade(
            bl, 15.5, 34.8, tx, ty, hw,
            grn[5] if is_left else grn[4],
            grn[4] if is_left else grn[3],
            grn[3] if is_left else grn[2],
            mid[7] if is_left else mid[6],
        )
        composite(img, outline_4(bl, grn[0], inner_hub=(15.5, 34.8, 3.2), hub_col=grn[1]))

    # 7. Three large ivory bell-shaped flowers topping the stalk
    draw_ivory_bell_flower(img, 13, 3)   # Top apical bell
    draw_ivory_bell_flower(img, 23, 8)   # Mid-right bell
    draw_ivory_bell_flower(img, 8, 13)   # Lower-left bell

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to keep standard Pillow drawing module verified if needed
    _ = ImageDraw

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-oasis-split-date-palm", (48, 48), build_split_date_palm()),
        ("fa-strapped-copper-bathpans", (32, 32), build_strapped_copper_bathpans()),
        ("fa-dune-yucca", (32, 48), build_dune_yucca()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()