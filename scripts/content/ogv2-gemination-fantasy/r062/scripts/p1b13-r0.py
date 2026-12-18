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
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}
TRANSPARENT = (0, 0, 0, 0)


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def blit_pattern(
    img: Image.Image,
    x0: int,
    y0: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch in cmap:
                put(img, x0 + dx, y0 + dy, cmap[ch])


def draw_ellipse_shadow(
    img: Image.Image,
    cx: float,
    cy: float,
    rx_outer: float,
    ry_outer: float,
    rx_inner: float,
    ry_inner: float,
) -> None:
    ink = PAL["ink"]
    for y in range(img.height):
        for x in range(img.width):
            do = ((x - cx) / rx_outer) ** 2 + ((y - cy) / ry_outer) ** 2
            if do <= 1.0:
                di = ((x - cx) / rx_inner) ** 2 + ((y - cy) / ry_inner) ** 2
                put(img, x, y, ink[0] if di <= 1.0 else ink[1])


def build_spiral_candle() -> Image.Image:
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    brick = PAL["brick"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    darkwood = PAL["darkwood"]
    red = PAL["red"]
    white = PAL["white"]

    # 1. Soft opaque contact shadow under the clay saucer
    draw_ellipse_shadow(img, 16.0, 26.9, 12.6, 3.6, 10.0, 2.5)

    # 2. Broad clay saucer in 3/4 view (concave dish + rolled lip + curved belly/foot)
    saucer_mask = [[False] * 32 for _ in range(32)]
    for y in range(17, 30):
        for x in range(2, 30):
            inside = False
            for step in range(11):
                t = step / 10.0
                cy_t = 22.5 + 3.1 * (t ** 1.15)
                rx_t = 13.6 - 4.4 * (t ** 1.35)
                ry_t = 4.6 - 1.3 * t
                if ((x - 15.5) / rx_t) ** 2 + ((y - cy_t) / ry_t) ** 2 <= 1.0:
                    inside = True
                    break
            saucer_mask[y][x] = inside

    for y in range(17, 30):
        for x in range(2, 30):
            if not saucer_mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < 32 and 0 <= ny < 32 and saucer_mask[ny][nx]):
                    is_edge = True
                    break
            if is_edge:
                put(img, x, y, brick[0])
                continue

            dx_n = (x - 15.5) / 13.6
            dy_n = (y - 22.5) / 4.6
            d_rim_outer = dx_n * dx_n + dy_n * dy_n
            d_dish_in = ((x - 15.5) / 11.1) ** 2 + ((y - 22.7) / 3.25) ** 2

            if d_dish_in <= 1.0:
                # Concave clay interior basin + cast shadow from wax coil
                d_coil_shad = ((x - 16.3) / 8.0) ** 2 + ((y - 23.0) / 2.65) ** 2
                if d_coil_shad <= 0.86:
                    col = brick[0] if x > 18 else brick[1]
                elif d_coil_shad <= 1.12:
                    col = brick[2]
                else:
                    # Concave basin: top-left inner wall shaded, right-front floor lit
                    wall_dot = ((x - 15.5) / 11.1) * 0.65 + ((y - 22.7) / 3.25) * 0.75
                    if wall_dot < -0.35:
                        col = brick[2]
                    elif wall_dot < 0.10:
                        col = brick[3]
                    elif wall_dot < 0.55:
                        col = brick[4]
                    else:
                        col = brick[5]
                put(img, x, y, col)
            elif d_rim_outer <= 1.04 and y <= 22.5 + 4.6 * math.sqrt(max(0.0, 1.04 - dx_n * dx_n)):
                # Rolled terracotta rim top plane
                if 1.0 < d_dish_in <= 1.24 and dy_n < 0.35:
                    col = brick[2] if dx_n < 0.2 else brick[3]
                else:
                    rim_light = -0.68 * dx_n - 0.42 * dy_n
                    if rim_light > 0.38:
                        col = brick[6]
                    elif rim_light > 0.08:
                        col = brick[5]
                    elif rim_light > -0.24:
                        col = brick[4]
                    elif rim_light > -0.52:
                        col = brick[3]
                    else:
                        col = brick[2]
                put(img, x, y, col)
            else:
                # Front curved exterior belly & foot of clay saucer
                y_rim_front = 22.5 + 4.6 * math.sqrt(max(0.0, 1.0 - min(1.0, dx_n * dx_n)))
                if y - y_rim_front < 1.15:
                    col = brick[2] if dx_n < 0.25 else brick[1]
                else:
                    if dx_n < -0.42:
                        col = brick[4]
                    elif dx_n < 0.05:
                        col = brick[3]
                    elif dx_n < 0.48:
                        col = brick[2]
                    else:
                        col = brick[1]
                put(img, x, y, col)

    # 3. Single thick coil of honey-colored wax winding upward around a hollow center
    pitch_rad = math.radians(26.0)
    sin_p = math.sin(pitch_rad)
    cos_p = math.cos(pitch_rad)

    samples = []
    n_samples = 1400
    for i in range(n_samples + 1):
        s = i / n_samples
        if s <= 0.88:
            u = s / 0.88
            theta = -0.50 * math.pi + u * 2.85 * 2.0 * math.pi
            rad = 6.25 - 0.50 * u
            yw = 0.25 + 12.15 * u
            rt = 2.25 - 0.10 * u
        else:
            v = (s - 0.88) / 0.12
            ve = v * v * (3.0 - 2.0 * v)
            theta = 5.20 * math.pi + v * 0.42 * math.pi
            rad = 5.75 * (1.0 - 0.82 * ve)
            yw = 12.40 + 0.95 * ve
            rt = 2.15 * (1.0 - 0.32 * ve)

        xc = rad * math.cos(theta)
        zc = rad * math.sin(theta)
        xcam = xc
        ycam = yw * cos_p - zc * sin_p
        zcam = zc * cos_p + yw * sin_p
        samples.append((s, xc, yw, zc, xcam, ycam, zcam, rt))

    wax_hit = [[None] * 32 for _ in range(32)]
    cx_scr = 15.5
    cy_scr = 23.1

    for py in range(6, 27):
        y_view = cy_scr - py
        for px in range(5, 27):
            x_view = px - cx_scr
            best = None
            for s, xc, yw, zc, xcam, ycam, zcam, rt in samples:
                dx = x_view - xcam
                if abs(dx) > rt:
                    continue
                dy = y_view - ycam
                if abs(dy) > rt:
                    continue
                d2 = dx * dx + dy * dy
                r2 = rt * rt
                if d2 <= r2:
                    dz = math.sqrt(r2 - d2)
                    zhit = zcam + dz
                    # Reconstruct world Y to clip bottom cleanly onto saucer dish floor
                    yw_hit = (y_view) * cos_p + zhit * sin_p
                    if yw_hit < -0.15:
                        continue
                    if best is None or zhit > best[0]:
                        nx = dx / rt
                        ny = dy / rt
                        nz = dz / rt
                        xw_hit = x_view
                        zw_hit = zhit * cos_p - y_view * sin_p
                        best = (zhit, s, nx, ny, nz, xw_hit, yw_hit, zw_hit, xc, zc)
            wax_hit[py][px] = best

    for py in range(6, 27):
        for px in range(5, 27):
            hit = wax_hit[py][px]
            if hit is None:
                continue
            zhit, s, nx, ny, nz, xw, yw, zw, xc, zc = hit

            # Outer silhouette outline of the wax material
            is_outer = False
            for npx, npy in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                if not (0 <= npx < 32 and 0 <= npy < 32) or wax_hit[npy][npx] is None:
                    is_outer = True
                    break
            if is_outer:
                put(img, px, py, yellow[0])
                continue

            # Detect inner rim overhanging the hollow center vs helical coil seams
            overhangs_hollow = False
            for npx, npy in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                nhit = wax_hit[npy][npx]
                if nhit is not None and abs(s - nhit[1]) > 0.18 and zhit - nhit[0] > 2.2:
                    overhangs_hollow = True
                    break
            if overhangs_hollow:
                put(img, px, py, yellow[0])
                continue

            # Helical seam where an upper coil turn rests upon the turn below
            below_hit = wax_hit[py + 1][px] if py + 1 < 32 else None
            above_hit = wax_hit[py - 1][px] if py - 1 >= 0 else None

            radial_dot = (xw - xc) * xc + (zw - zc) * zc
            is_hollow_cavity = (radial_dot < -0.25) and (zw < 1.8) and (s < 0.89)

            if below_hit is not None and abs(s - below_hit[1]) > 0.18 and abs(zhit - below_hit[0]) <= 3.2:
                # Underside crease of upper winding
                if is_hollow_cavity or xw > 0.8:
                    col = yellow[0]
                else:
                    col = yellow[1] if xw > -3.2 else orange[2]
                put(img, px, py, col)
                continue

            if is_hollow_cavity:
                # Deep shaded interior wall of the hollow center
                if yw < 9.8 or xw < -1.2:
                    col = yellow[0]
                elif yw < 11.4:
                    col = yellow[1]
                else:
                    col = orange[2]
                put(img, px, py, col)
                continue

            # Exterior honey-wax coil shading (top-left light + warm flame glow near wick)
            light = -0.54 * nx + 0.62 * ny + 0.57 * nz
            if above_hit is not None and abs(s - above_hit[1]) > 0.18 and abs(zhit - above_hit[0]) <= 3.2:
                light += 0.18  # Rounded upper catch-light right below helical seam

            dist_flame = math.hypot(px - 15.5, py - 7.5)
            if dist_flame < 4.5 and yw > 10.5:
                light += (4.5 - dist_flame) * 0.08

            if light > 0.66:
                col = yellow[5]
            elif light > 0.42:
                col = yellow[4]
            elif light > 0.18:
                col = yellow[3]
            elif light > -0.05:
                col = orange[3]
            elif light > -0.28:
                col = yellow[2]
            elif light > -0.50:
                col = orange[2]
            else:
                col = yellow[1]
            put(img, px, py, col)

    # Warm melted honey pool accent where the short wick emerges at the coil tip (above hollow center)
    put(img, 14, 9, yellow[4])
    put(img, 15, 9, yellow[5])
    put(img, 16, 9, yellow[4])

    # 4. Short lit wick + bright flame directly above the hollow center (y=1..9)
    flame_rows = [
        "..0...",
        ".1y0..",
        ".1h40.",
        "14wh30",
        "0ywh30",
        "03hr20",
        ".0kd0.",
        "..kk..",
        "..k...",
    ]
    flame_map = {
        "0": orange[0],
        "1": orange[1],
        "2": orange[2],
        "3": orange[3],
        "4": orange[4],
        "y": yellow[4],
        "h": yellow[5],
        "w": white[6],
        "r": red[3],
        "k": darkwood[0],
        "d": darkwood[2],
    }
    blit_pattern(img, 13, 1, flame_rows, flame_map)

    return img


def build_cloud_seat() -> Image.Image:
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    ink = PAL["ink"]
    white = PAL["white"]
    red = PAL["red"]

    # 1. Ground contact shadow under both block feet and softer bridge shadow under suspended seat
    for y in range(26, 30):
        for x in range(1, 31):
            # Left foot shadow
            dl = ((x - 5.3) / 5.0) ** 2 + ((y - 27.8) / 2.1) ** 2
            # Right foot shadow
            dr = ((x - 26.3) / 5.0) ** 2 + ((y - 27.8) / 2.1) ** 2
            if dl <= 0.62 or dr <= 0.62:
                put(img, x, y, ink[0])
            elif dl <= 1.0 or dr <= 1.0:
                put(img, x, y, ink[1])
            elif 10 <= x <= 21 and y in (27, 28):
                if y == 28 or (12 <= x <= 19):
                    put(img, x, y, ink[1])

    # 2. Backless red lacquer seat (3/4 top plane + glossy bevel + arched front apron)
    seat_rows = [
        "00000000000000",  # y=13: back edge
        "23344333333221",  # y=14: 3/4 top plane
        "23454333333321",  # y=15: 3/4 top plane with glossy diagonal lacquer sheen
        "34543333333221",  # y=16: 3/4 top plane
        "45555444433321",  # y=17: front rounded lacquer lip highlight
        "33322222221111",  # y=18: front vertical face
        "21112222111011",  # y=19: recessed lacquer apron panel
        "22111111111111",  # y=20: lower skirt
        "21000000000011",  # y=21: arched cutout center + side brackets
        "000........000",  # y=22: bracket tips
    ]
    red_map = {str(i): red[i] for i in range(6)}
    blit_pattern(img, 9, 13, seat_rows, red_map)

    # 3. Two white stone arms: each carved into a single bold cloud curl above a block foot
    # Left stone arm (x=1..10, y=6..28): 3/4 top dome + continuous spiral cloud volute + stepped block foot
    left_arm_rows = [
        "..000000..",  # y=6: top-back outline of cloud crest
        ".06666650.",  # y=7: bright 3/4 top plane of carved cloud arm
        "0666665540",  # y=8: 3/4 top plane depth
        "0665566540",  # y=9: front-top crest bevel
        "0655555440",  # y=10: upper cloud face
        "0654000440",  # y=11: bold spiral groove top arc
        "0550665040",  # y=12: spiral groove sides + plump lit inner scroll
        "0540655030",  # y=13: spiral center
        "0540500330",  # y=14: tight spiral eye curl
        "0540444320",  # y=15: lower scroll sweep
        "044300020.",  # y=16: spiral channel joins outer inward-curling cloud notch
        ".0544320..",  # y=17: crisp under-curl waist notch
        ".0544320..",  # y=18: cloud neck above block foot
        ".0443320..",  # y=19
        ".0433210..",  # y=20
        "065432250.",  # y=21: stepped 3/4 plinth top ledge of block foot
        "066655540.",  # y=22: bright front-top edge of block foot
        "055544420.",  # y=23: rectangular block foot front & inner-side depth
        "054443320.",  # y=24
        "044433320.",  # y=25
        "044333210.",  # y=26
        "033322110.",  # y=27
        "000000000.",  # y=28: flat block foot base
    ]

    # Right stone arm (x=21..30, y=6..28): mirrored cloud-curl geometry, shaded with top-left lighting
    right_arm_rows = [
        "..000000..",  # y=6
        ".06665540.",  # y=7: 3/4 top plane lit from top-left
        "0655555430",  # y=8: 3/4 top plane
        "0556544430",  # y=9: front-top crest bevel
        "0554444320",  # y=10
        "0540004320",  # y=11: bold spiral groove top arc
        "0506540320",  # y=12: spiral groove sides + lit left edge of inner scroll
        "0405540320",  # y=13
        "0440040320",  # y=14: tight spiral eye curl
        "0444330310",  # y=15
        ".030002310",  # y=16: under-curl groove joins inward notch
        "..0443320.",  # y=17: crisp under-curl waist notch
        "..0443320.",  # y=18
        "..0433210.",  # y=19
        "..0332210.",  # y=20
        ".063223430",  # y=21: stepped 3/4 plinth top ledge of right block foot
        ".065554430",  # y=22: top-front edge of right block foot
        ".044443320",  # y=23: block foot front face (darker toward right)
        ".044433210",  # y=24
        ".043332210",  # y=25
        ".033322110",  # y=26
        ".022221110",  # y=27
        ".000000000",  # y=28: flat block foot base
    ]

    white_map = {str(i): white[i] for i in range(7)}
    blit_pattern(img, 1, 6, left_arm_rows, white_map)
    blit_pattern(img, 21, 6, right_arm_rows, white_map)

    return img


def build_crown_planter() -> Image.Image:
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    white = PAL["white"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    soil = PAL["soil"]
    foliage = PAL["foliage"]
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the planter's curved foot
    draw_ellipse_shadow(img, 16.0, 28.0, 11.4, 2.9, 8.8, 1.9)

    # 2. Back crown rim points + dark soil interior (3/4 open top of crown basin)
    back_points_top = {
        6: 13, 7: 12, 8: 12, 9: 13,
        10: 14, 11: 14, 12: 14, 13: 13,
        14: 12, 15: 11, 16: 11, 17: 12,
        18: 13, 19: 14, 20: 14, 21: 14,
        22: 13, 23: 12, 24: 12, 25: 13,
    }
    for x, yt in back_points_top.items():
        put(img, x, yt, white[0])
        for y in range(yt + 1, 17):
            # Inner wall of back crown points (top-left light casts interior shadow on left, lights right)
            col = white[2] if x < 14 else (white[3] if x < 20 else white[4])
            if y == yt + 1:
                col = white[4] if x < 18 else white[3]
            put(img, x, y, col)

    # Dark garden soil visible inside the 3/4 elliptical basin opening
    for y in range(13, 20):
        for x in range(5, 27):
            ds = ((x - 15.5) / 10.4) ** 2 + ((y - 16.3) / 3.0) ** 2
            if ds <= 1.0:
                if y <= 14 or ((x - 15.5) / 10.4 + (y - 16.3) / 3.0 < -0.35):
                    col = soil[0]
                elif (x + y * 3) % 5 == 0:
                    col = soil[3]
                elif x > 15:
                    col = soil[2]
                else:
                    col = soil[1]
                put(img, x, y, col)

    # 3. Daffodil stems and pointed strap leaves rising out of the 3 valleys between front crown points
    # Drawn before the front crown wall so the front blunt points genuinely occlude the lower stems
    leaf_polygons = [
        # Left cluster (Valley 1 around x=7..9)
        ([(6, 17), (3, 12), (5, 11), (8, 17)], foliage[2], foliage[0]),
        ([(8, 18), (9, 10), (11, 9), (10, 17)], foliage[4], foliage[0]),
        # Center cluster (Valley 2 around x=14..17)
        ([(14, 18), (11, 10), (13, 9), (15, 18)], foliage[3], foliage[0]),
        ([(16, 18), (18, 9), (20, 10), (18, 18)], foliage[2], foliage[0]),
        # Right cluster (Valley 3 around x=22..24)
        ([(22, 17), (20, 9), (22, 10), (24, 18)], foliage[3], foliage[0]),
        ([(23, 17), (26, 11), (28, 12), (25, 17)], foliage[2], foliage[0]),
    ]
    for pts, fill_c, out_c in leaf_polygons:
        draw.polygon(pts, fill=fill_c, outline=out_c)

    # Main flower stems rising to the 3 bloom centers
    stems = [
        [(8, 18), (7, 15), (6, 12), (5, 10)],       # Left stem
        [(15, 19), (15, 14), (15, 9), (15, 7)],     # Center stem
        [(23, 18), (24, 15), (25, 12), (26, 10)],   # Right stem
    ]
    for chain in stems:
        for i in range(len(chain) - 1):
            x0, y0 = chain[i]
            x1, y1 = chain[i + 1]
            draw.line([(x0 - 1, y0), (x1 - 1, y1)], fill=foliage[0])
            draw.line([(x0 + 1, y0), (x1 + 1, y1)], fill=foliage[0])
        for i in range(len(chain) - 1):
            x0, y0 = chain[i]
            x1, y1 = chain[i + 1]
            draw.line([(x0, y0), (x1, y1)], fill=foliage[4])

    # Crisp highlight pixels along lit upper-left leaf edges
    for lx, ly in [(4, 12), (5, 13), (10, 10), (10, 11), (12, 10), (13, 11), (21, 10), (21, 11), (26, 12)]:
        put(img, lx, ly, foliage[5])

    # 4. Front wall of crown-shaped white stone planter (4 bold blunt points with 3 deep valleys)
    front_crown_top = {
        3: 14, 4: 13, 5: 13, 6: 15,         # Blunt Point 1 (far-left)
        7: 17, 8: 18, 9: 17,                # Valley 1 (left daffodil rises here)
        10: 15, 11: 14, 12: 14, 13: 16,     # Blunt Point 2 (front-mid-left)
        14: 18, 15: 19, 16: 19, 17: 18,     # Valley 2 (center daffodil rises here)
        18: 16, 19: 14, 20: 14, 21: 15,     # Blunt Point 3 (front-mid-right)
        22: 17, 23: 18, 24: 17,             # Valley 3 (right daffodil rises here)
        25: 15, 26: 13, 27: 13, 28: 14,     # Blunt Point 4 (far-right)
    }

    for y in range(13, 26):
        taper = max(0, (y - 14) * 3 // 10)
        xl = 3 + taper
        xr = 28 - taper
        for x in range(xl, xr + 1):
            yt = front_crown_top.get(x, 19)
            if y < yt:
                continue
            if x == xl or x == xr or y == yt:
                put(img, x, y, white[0])
                continue
            # 1-2px bright 3/4 top rim thickness on every blunt point & valley lip
            is_blunt_tip = x in (4, 5, 11, 12, 19, 20, 26, 27)
            if y == yt + 1 or (is_blunt_tip and y == yt + 2):
                col = white[6] if x <= 16 else (white[5] if x <= 23 else white[4])
                put(img, x, y, col)
                continue

            # Cylindrical white stone body shading with subtle crown-point vertical flutes
            dx_n = (x - 15.5) / 11.5
            if dx_n < -0.55:
                col = white[4]
            elif dx_n < -0.10:
                col = white[6] if x in (10, 11) else white[5]
            elif dx_n < 0.25:
                col = white[5] if x == 12 else white[4]
            elif dx_n < 0.58:
                col = white[2] if x == 21 else white[3]
            elif dx_n < 0.80:
                col = white[2]
            else:
                col = white[1]
            put(img, x, y, col)

    # 5. Broad gold band around the planter's curved foot (y=23..29 following 3/4 bottom ellipse)
    for x in range(6, 26):
        curve = int(round(1.9 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 10.0) ** 2))))
        y_top = 23 + curve
        y_bot = 27 + curve
        for y in range(y_top, y_bot + 1):
            if x in (6, 25) or y in (y_top, y_bot):
                # Soften top-left inner gold seam slightly, keep outer/bottom crisp yellow[0]
                if y == y_top and 8 <= x <= 14:
                    put(img, x, y, yellow[1])
                else:
                    put(img, x, y, yellow[0])
                continue

            dx_n = (x - 15.5) / 9.5
            if y == y_top + 1:
                # Upper bevel catch-light on the broad gold band
                if dx_n < -0.10:
                    col = yellow[5]
                elif dx_n < 0.35:
                    col = yellow[4]
                elif dx_n < 0.70:
                    col = yellow[3]
                else:
                    col = yellow[2]
            else:
                # Broad metallic gold cylinder body
                if dx_n < -0.58:
                    col = yellow[3]
                elif dx_n < -0.18:
                    col = yellow[5] if y == y_top + 2 and -0.45 < dx_n < -0.22 else yellow[4]
                elif dx_n < 0.25:
                    col = yellow[3]
                elif dx_n < 0.62:
                    col = yellow[2]
                else:
                    col = yellow[1]
            put(img, x, y, col)

    # 6. Three yellow trumpet daffodil blooms (radiating yellow petals + projecting orange trumpets)
    bloom_cmap = {
        "o": yellow[0],
        "d": yellow[1],
        "m": yellow[3],
        "y": yellow[4],
        "h": yellow[5],
        "r": orange[1],
        "t": orange[2],
        "T": orange[3],
        "F": orange[4],
        "L": orange[5],
    }

    left_bloom = [
        "..dd..do.",
        ".dhhddyyo",
        "dhhyyyymo",
        "dhFLTtymo",
        ".oLrFTtyo",
        ".dFFrmymo",
        ".dyymymo.",
        "..oyoomo.",
        "...o..o..",
    ]

    center_bloom = [
        "..dd..do..",
        ".dhhddhyo.",
        "dhhyhyyymo",
        "dhytTTtymo",
        ".oyFLrFtyo",
        ".dhyFLFrmo",
        ".dyymrrymo",
        "..oymoomo.",
        "...oo..o..",
    ]

    right_bloom = [
        ".dd..do..",
        "dhhddyyo.",
        "dhyyyymmo",
        "dhytTFLmo",
        "dyytTFrFo",
        ".oymrFFro",
        "..oymymmo",
        "..omoomo.",
        "...o..o..",
    ]

    blit_pattern(img, 1, 4, left_bloom, bloom_cmap)
    blit_pattern(img, 11, 1, center_bloom, bloom_cmap)
    blit_pattern(img, 22, 4, right_bloom, bloom_cmap)

    return img


def validate_sprite(sprite_id: str, img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: unauthorized RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely blank")


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-temple-spiral-candle": build_spiral_candle(),
        "fa-temple-cloud-seat": build_cloud_seat(),
        "fa-temple-crown-planter": build_crown_planter(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()