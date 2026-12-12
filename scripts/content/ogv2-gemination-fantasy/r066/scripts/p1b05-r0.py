import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_ellipse(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color: tuple[int, int, int, int],
) -> None:
    for y in range(max(0, int(math.floor(cy - ry - 1))), min(img.height, int(math.ceil(cy + ry + 2)))):
        for x in range(max(0, int(math.floor(cx - rx - 1))), min(img.width, int(math.ceil(cx + rx + 2)))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)


def stamp_grid(
    img: Image.Image,
    ox: int,
    oy: int,
    rows: list[str],
    legend: dict[str, tuple[int, int, int, int] | None],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            val = legend[ch]
            if val is None:
                if 0 <= ox + dx < img.width and 0 <= oy + dy < img.height:
                    img.putpixel((ox + dx, oy + dy), (0, 0, 0, 0))
            else:
                put_px(img, ox + dx, oy + dy, val)


def draw_stacked_shield_blanks() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = RAMP["steel"]
    sh_outer = RAMP["pavement"][0]
    sh_inner = RAMP["ink"][0]

    # Soft opaque contact shadow under the three shield blanks and three near points
    fill_ellipse(img, 8.0, 27.5, 5.2, 2.2, sh_outer)
    fill_ellipse(img, 16.0, 28.2, 5.6, 2.2, sh_outer)
    fill_ellipse(img, 24.5, 27.2, 5.2, 2.2, sh_outer)
    fill_ellipse(img, 16.0, 22.0, 12.2, 5.5, sh_outer)
    fill_ellipse(img, 8.2, 27.5, 3.6, 1.5, sh_inner)
    fill_ellipse(img, 16.0, 28.2, 3.8, 1.5, sh_inner)
    fill_ellipse(img, 24.5, 27.2, 3.6, 1.5, sh_inner)

    def render_kite_blank(
        tx: float,
        ty: float,
        bx: float,
        by: float,
        half_w: float,
        shade_shift: int,
        add_boss_scribe: bool = False,
    ) -> None:
        vx = bx - tx
        vy = by - ty
        length = math.hypot(vx, vy)
        ux, uy = vx / length, vy / length
        nx, ny = -uy, ux

        top_mask = [[False] * 32 for _ in range(32)]
        coords_sd = [[(0.0, 0.0, 1.0)] * 32 for _ in range(32)]

        for y in range(32):
            for x in range(32):
                px_v = x - tx
                py_v = y - ty
                s = (px_v * ux + py_v * uy) / length
                d = px_v * nx + py_v * ny

                s_min = -0.05 + 0.14 * ((abs(d) / half_w) ** 2)
                if s < s_min or s > 1.01:
                    continue

                if s <= 0.24:
                    u_sh = max(0.0, min(1.0, (s - s_min) / (0.24 - s_min + 1e-5)))
                    w = half_w * (0.93 + 0.07 * math.sin(u_sh * math.pi * 0.5))
                else:
                    t = max(0.0, min(1.0, (s - 0.24) / 0.76))
                    w = half_w * ((1.0 - t) ** 0.86) + 0.35 * (1.0 - t)

                if abs(d) <= w:
                    top_mask[y][x] = True
                    coords_sd[y][x] = (s, d, max(0.8, w))

        tip_ix, tip_iy = int(round(bx)), int(round(by))
        if 0 <= tip_ix < 32 and 0 <= tip_iy < 32:
            top_mask[tip_iy][tip_ix] = True
            coords_sd[tip_iy][tip_ix] = (1.0, 0.0, 0.8)
        if 0 <= tip_ix < 32 and 0 <= tip_iy - 1 < 32:
            top_mask[tip_iy - 1][tip_ix] = True

        # Extrude downward by 3 px to form visible 3/4 vertical edge thickness + bottom outline
        full_mask = [[False] * 32 for _ in range(32)]
        for y in range(32):
            for x in range(32):
                if top_mask[y][x]:
                    for dy in (0, 1, 2, 3):
                        if y + dy < 32:
                            full_mask[y + dy][x] = True

        # Cast occlusion drop shadow onto underlying shields
        for y in range(32):
            for x in range(32):
                if full_mask[y][x]:
                    for sdx, sdy, scol in ((1, 1, st[0]), (1, 2, st[1]), (0, 2, st[1])):
                        sx, sy = x + sdx, y + sdy
                        if 0 <= sx < 32 and 0 <= sy < 32 and not full_mask[sy][sx]:
                            cur = img.getpixel((sx, sy))
                            if cur[3] == 255 and cur not in (sh_outer, sh_inner):
                                img.putpixel((sx, sy), scol)

        # Paint the thick front/side extruded rim and arched top blank surface
        for y in range(32):
            for x in range(32):
                if not full_mask[y][x]:
                    continue

                is_outer_border = False
                for dx_n, dy_n in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx_i, ny_i = x + dx_n, y + dy_n
                    if nx_i < 0 or nx_i >= 32 or ny_i < 0 or ny_i >= 32 or not full_mask[ny_i][nx_i]:
                        is_outer_border = True
                        break

                if is_outer_border:
                    img.putpixel((x, y), st[0])
                    continue

                if not top_mask[y][x]:
                    # Front/side thickness face of the steel shield blank
                    src_y = y - 1 if (y - 1 >= 0 and top_mask[y - 1][x]) else max(0, y - 2)
                    _, d_val, _ = coords_sd[src_y][x]
                    if d_val < -0.5:
                        img.putpixel((x, y), st[max(1, 3 + shade_shift)])
                    elif d_val < 1.2:
                        img.putpixel((x, y), st[max(1, 2 + shade_shift)])
                    else:
                        img.putpixel((x, y), st[1])
                    continue

                s, d, w = coords_sd[y][x]
                rn = d / w

                # Step bevel highlight where top plane meets vertical front thickness
                is_front_cliff = (y + 1 < 32) and (not top_mask[y + 1][x])

                # Convex kite curvature lit from top-left: upper shoulders form broad top plane,
                # lower tapered half slopes forward-downward
                dome_light = 0.52 - 0.36 * rn - 0.28 * s + 0.16 * (1.0 - rn * rn)
                if dome_light > 0.68:
                    idx = 6
                elif dome_light > 0.52:
                    idx = 5
                elif dome_light > 0.36:
                    idx = 4
                elif dome_light > 0.20:
                    idx = 3
                else:
                    idx = 2

                # Forged centerline spine ridge down the kite blank
                if 0.08 < s < 0.90:
                    if -0.85 <= d < -0.05:
                        idx = min(6, idx + 1)
                    elif -0.05 <= d <= 0.75:
                        idx = max(2, idx - 1)

                # Subtle hammer-planished facets on raw unfinished silver-steel
                if ((x * 3 + y * 5) % 11 == 0) and 0.12 < s < 0.78 and abs(rn) < 0.72:
                    idx = min(6, idx + 1) if rn < 0 else max(2, idx - 1)

                if is_front_cliff:
                    idx = min(6, idx + 1) if rn < 0.1 else max(2, idx - 1)

                idx = max(1, min(6, idx + shade_shift))
                img.putpixel((x, y), st[idx])

        # Unfinished pilot rivet punch dimples near the broad shoulders
        for ps, prn in ((0.14, -0.68), (0.14, 0.68), (0.46, -0.65), (0.46, 0.65)):
            w_approx = half_w if ps < 0.25 else half_w * 0.72
            px_f = tx + ux * (ps * length) + nx * (prn * w_approx)
            py_f = ty + uy * (ps * length) + ny * (prn * w_approx)
            rx_i, ry_i = int(round(px_f)), int(round(py_f))
            if 0 <= rx_i < 32 and 0 <= ry_i < 32 and top_mask[ry_i][rx_i]:
                img.putpixel((rx_i, ry_i), st[1])

        # Scribed circular boss/umbo ring on the top shield's broad upper plane
        if add_boss_scribe:
            bcx = tx + ux * (0.25 * length)
            bcy = ty + uy * (0.25 * length)
            for y in range(32):
                for x in range(32):
                    if not top_mask[y][x]:
                        continue
                    dist = math.hypot((x - bcx) * 0.85, (y - bcy) * 1.15)
                    if 2.1 <= dist <= 2.85:
                        sh_c = st[3] if (x < bcx or y < bcy) else st[5]
                        img.putpixel((x, y), sh_c)

    # Bottom-left blank: angled down-left to point 1 at (6, 25..28)
    render_kite_blank(tx=9.5, ty=6.0, bx=6.0, by=25.0, half_w=6.8, shade_shift=-1)
    # Middle-right blank: angled down-right to point 2 at (25, 25..28)
    render_kite_blank(tx=22.0, ty=5.0, bx=25.5, by=25.0, half_w=6.8, shade_shift=-1)
    # Top-center blank: slightly askew, broad silver shoulders tapering to point 3 at (15.5, 26..29)
    render_kite_blank(tx=14.8, ty=3.0, bx=15.8, by=26.0, half_w=7.3, shade_shift=0, add_boss_scribe=True)

    return img


def draw_brass_samovar_shell() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    br = RAMP["yellow"]
    ku = RAMP["kuro"]
    sh_outer = RAMP["pavement"][0]
    sh_inner = RAMP["ink"][0]

    # Ground contact shadow beneath flared foot
    fill_ellipse(img, 16.0, 28.2, 8.5, 2.3, sh_outer)
    fill_ellipse(img, 16.2, 28.3, 6.2, 1.5, sh_inner)

    cx = 15.5

    # Profile radii for flared foot, waist, swollen belly, and neck collar
    profile: dict[int, float] = {
        7: 5.5,
        8: 5.8,
        9: 7.3,
        10: 8.6,
        11: 9.4,
        12: 9.8,
        13: 9.8,
        14: 9.5,
        15: 9.0,
        16: 8.3,
        17: 7.5,
        18: 6.5,
        19: 5.6,
        20: 4.6,
        21: 3.8,
        22: 3.4,
        23: 3.6,
        24: 4.8,
        25: 6.4,
        26: 7.4,
        27: 7.5,
    }

    body_mask = [[False] * 32 for _ in range(32)]
    for y, rx in profile.items():
        for x in range(32):
            if abs(x - cx) <= rx:
                body_mask[y][x] = True

    # Curved 3/4 bottom contour of the flared foot (y=26..29)
    for y in range(25, 30):
        for x in range(32):
            dx = (x - cx) / 7.5
            dy = (y - 26.8) / 2.3
            if dx * dx + dy * dy <= 1.0:
                body_mask[y][x] = True

    # Top neck collar ellipse (y=2..8)
    for y in range(2, 9):
        for x in range(32):
            dx = (x - cx) / 6.3
            dy = (y - 4.8) / 2.7
            if dx * dx + dy * dy <= 1.0:
                body_mask[y][x] = True

    # Render brass shell body with 3/4 top-left lighting & unfinished spun/hammered seams
    for y in range(32):
        for x in range(32):
            if not body_mask[y][x]:
                continue

            is_border = False
            for dx_n, dy_n in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + dx_n, y + dy_n
                if nx_i < 0 or nx_i >= 32 or ny_i < 0 or ny_i >= 32 or not body_mask[ny_i][nx_i]:
                    is_border = True
                    break

            if is_border:
                img.putpixel((x, y), br[0])
                continue

            rx_here = profile.get(y, 7.2 if y > 27 else 6.0)
            u = (x - cx) / max(1.0, rx_here)

            # Determine vertical surface tilt (upper belly & flared foot step face upward!)
            if 9 <= y <= 13:
                v_tilt = 0.55 - 0.10 * (y - 9)
            elif 14 <= y <= 21:
                v_tilt = -0.15 - 0.05 * (y - 14)
            elif 22 <= y <= 23:
                v_tilt = -0.20
            elif 24 <= y <= 26:
                v_tilt = 0.38
            else:
                v_tilt = -0.10

            light = 0.48 - 0.42 * u + 0.35 * v_tilt + 0.14 * (1.0 - u * u)

            # Subtle cylindrical reflected bounce along far right inner rim
            if 0.68 < u < 0.88 and 11 <= y <= 20:
                light += 0.14

            if light > 0.80:
                idx = 5
            elif light > 0.60:
                idx = 4
            elif light > 0.40:
                idx = 3
            elif light > 0.22:
                idx = 2
            else:
                idx = 1

            # Curved 3/4 unfinished solder seam around mid-belly and neck collar base
            seam_y = int(round(13.6 + 1.5 * math.sqrt(max(0.0, 1.0 - u * u))))
            neck_seam_y = int(round(7.6 + 1.1 * math.sqrt(max(0.0, 1.0 - u * u))))
            foot_seam_y = int(round(23.2 + 0.9 * math.sqrt(max(0.0, 1.0 - u * u))))
            if y == seam_y or y == neck_seam_y or y == foot_seam_y:
                idx = max(1, idx - 1)
            elif y == seam_y + 1 and u < 0.35:
                idx = min(5, idx + 1)

            # Planishing hammer texture on unfinished brass belly
            if 10 <= y <= 19 and ((x * 5 + y * 3) % 13 == 0) and abs(u) < 0.65:
                idx = min(5, idx + 1) if u < -0.1 else max(1, idx - 1)

            img.putpixel((x, y), br[idx])

    # Carve & shade the top open neck rim and dark hollow interior (3/4 top-down ellipse)
    for y in range(2, 9):
        for x in range(9, 23):
            dx_o = (x - cx) / 6.3
            dy_o = (y - 4.8) / 2.7
            d_outer = dx_o * dx_o + dy_o * dy_o
            if d_outer > 1.0:
                continue

            dx_i = (x - cx) / 4.5
            dy_i = (y - 4.7) / 1.65
            d_inner = dx_i * dx_i + dy_i * dy_i

            if d_inner <= 1.0:
                # Deep dark open neck cavity
                if x < cx - 0.5 or y < 4.7:
                    img.putpixel((x, y), ku[0])
                elif x > cx + 2.2 and y >= 5:
                    img.putpixel((x, y), br[0])
                else:
                    img.putpixel((x, y), ku[1])
            elif d_inner <= 1.38:
                img.putpixel((x, y), br[0])
            elif d_outer >= 0.76:
                img.putpixel((x, y), br[0])
            else:
                # Top plane of brass neck lip
                if x < cx and y <= 5:
                    img.putpixel((x, y), br[5])
                elif x < cx + 2:
                    img.putpixel((x, y), br[4])
                else:
                    img.putpixel((x, y), br[3])

    # Two high loop handles (with crisp transparent negative-space holes)
    handle_legend: dict[str, tuple[int, int, int, int] | None] = {
        "0": br[0],
        "1": br[1],
        "2": br[2],
        "3": br[3],
        "4": br[4],
        "5": br[5],
        "X": None,
    }

    left_handle = [
        ".000....",
        "05440...",
        "040040..",
        "040XX030",
        "040XXX03",
        "030XX0..",
        "030XX0..",
        ".030X0..",
        ".03300..",
        "..0223..",
        "...000..",
    ]
    stamp_grid(img, 1, 5, left_handle, handle_legend)

    right_handle = [
        "....000.",
        "...03430",
        "..030020",
        "020XX020",
        "20XXX020",
        "..0XX020",
        "..0XX010",
        "..0X020.",
        "..00210.",
        "..2110..",
        "..000...",
    ]
    stamp_grid(img, 23, 5, right_handle, handle_legend)

    # Blunt forward spout protruding from lower front belly (with dark open bore)
    spout_legend: dict[str, tuple[int, int, int, int] | None] = {
        "0": br[0],
        "1": br[1],
        "2": br[2],
        "3": br[3],
        "4": br[4],
        "5": br[5],
        "K": ku[0],
    }
    blunt_spout = [
        ".0000.",
        "045430",
        "045420",
        "030020",
        "03KK10",
        ".0210.",
        "..01..",
    ]
    stamp_grid(img, 13, 16, blunt_spout, spout_legend)

    return img


def draw_splayed_barrel_stove() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ku = RAMP["kuro"]
    or_r = RAMP["orange"]
    rd = RAMP["red"]
    yl = RAMP["yellow"]
    pv = RAMP["pavement"]
    sh_outer = pv[0]
    sh_inner = RAMP["ink"][0]

    # Soft opaque contact shadow under barrel, ash drawer, and all three stubby feet
    fill_ellipse(img, 15.5, 25.8, 10.5, 3.2, sh_outer)
    fill_ellipse(img, 6.0, 27.0, 3.2, 1.5, sh_outer)
    fill_ellipse(img, 20.8, 28.0, 3.2, 1.5, sh_outer)
    fill_ellipse(img, 26.8, 24.0, 2.8, 1.4, sh_outer)
    fill_ellipse(img, 15.5, 25.8, 7.6, 2.1, sh_inner)
    fill_ellipse(img, 6.0, 27.0, 2.0, 1.0, sh_inner)
    fill_ellipse(img, 20.8, 28.0, 2.0, 1.0, sh_inner)

    def draw_iron_plate(
        poly: list[tuple[int, int]],
        shade_fn,
    ) -> None:
        mask_img = Image.new("L", (32, 32), 0)
        ImageDraw.Draw(mask_img).polygon(poly, fill=255)
        mask = [[mask_img.getpixel((x, y)) > 0 for x in range(32)] for y in range(32)]
        for y in range(32):
            for x in range(32):
                if not mask[y][x]:
                    continue
                is_border = False
                for dx_n, dy_n in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx_i, ny_i = x + dx_n, y + dy_n
                    if nx_i < 0 or nx_i >= 32 or ny_i < 0 or ny_i >= 32 or not mask[ny_i][nx_i]:
                        is_border = True
                        break
                if is_border:
                    img.putpixel((x, y), ku[0])
                else:
                    img.putpixel((x, y), shade_fn(x, y, mask))

    # 1. Rear peeled iron plates splayed outward behind the coal bed
    draw_iron_plate(
        [(2, 4), (5, 2), (9, 3), (10, 8), (6, 10), (3, 7)],
        lambda x, y, m: ku[5] if y <= 4 else (or_r[1] if y >= 7 and x >= 6 else (or_r[0] if y >= 6 else ku[3])),
    )
    draw_iron_plate(
        [(11, 7), (12, 2), (16, 1), (19, 2), (20, 7), (15, 8)],
        lambda x, y, m: ku[5] if y <= 2 else (or_r[1] if y >= 6 else (or_r[0] if y == 5 else ku[2])),
    )
    draw_iron_plate(
        [(21, 8), (22, 3), (26, 2), (29, 4), (28, 7), (25, 10)],
        lambda x, y, m: ku[4] if y <= 4 else (or_r[1] if y >= 7 and x <= 25 else (or_r[0] if y >= 6 else ku[2])),
    )

    # 2. Intact lower iron barrel drum (x=6..25, y=10..24)
    barrel_mask = [[False] * 32 for _ in range(32)]
    for y in range(10, 25):
        for x in range(6, 26):
            if y <= 21:
                barrel_mask[y][x] = True
            else:
                dx = (x - 15.5) / 9.8
                dy = (y - 21.0) / 3.4
                if dx * dx + dy * dy <= 1.0:
                    barrel_mask[y][x] = True

    for y in range(32):
        for x in range(32):
            if not barrel_mask[y][x]:
                continue
            is_border = False
            for dx_n, dy_n in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + dx_n, y + dy_n
                if nx_i < 0 or nx_i >= 32 or ny_i < 0 or ny_i >= 32 or not barrel_mask[ny_i][nx_i]:
                    is_border = True
                    break
            if is_border:
                img.putpixel((x, y), ku[0])
                continue

            u = (x - 15.5) / 9.5
            if u < -0.55:
                idx = 3
            elif u < -0.15:
                idx = 4
            elif u < 0.25:
                idx = 3
            elif u < 0.65:
                idx = 2
            elif u < 0.85:
                idx = 1
            else:
                idx = 2

            # Riveted iron barrel hoop wrapping in 3/4 curve around mid-body
            hoop_y = int(round(15.3 + 1.4 * math.sqrt(max(0.0, 1.0 - u * u))))
            if y == hoop_y:
                idx = min(6, idx + 1)
                if x in (8, 12, 16, 20, 23):
                    idx = min(6, idx + 2)
            elif y == hoop_y + 1:
                idx = max(0, idx - 2)

            # Vertical barrel stave seam on right side
            if x == 20 and y != hoop_y:
                idx = 1

            img.putpixel((x, y), ku[idx])

    # 3. Third stubby foot on right-rear flank of the barrel
    iron_legend: dict[str, tuple[int, int, int, int] | None] = {
        "0": ku[0],
        "1": ku[1],
        "2": ku[2],
        "3": ku[3],
        "4": ku[4],
        "5": ku[5],
        "6": ku[6],
        "A": pv[4],
        "a": pv[3],
        "s": pv[2],
        "e": or_r[3],
    }
    foot_rear_right = [
        "030.",
        "0320",
        "0210",
        "0210",
        ".010",
        "..00",
    ]
    stamp_grid(img, 25, 19, foot_rear_right, iron_legend)

    # 4. Glowing orange coal bed occupying the wide 3/4 top opening (y=5..13, x=6..25)
    for y in range(5, 14):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.2
            dy = (y - 9.2) / 3.9
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue
            if d2 > 0.82:
                img.putpixel((x, y), or_r[0])
                continue

            # Lumpy coal chunks and glowing ember fissures
            chunk = ((x * 7 + y * 13) ^ (x * 3)) % 9
            if d2 < 0.22 and chunk in (0, 3, 6):
                col = yl[5]
            elif d2 < 0.45 and chunk in (1, 4, 7):
                col = or_r[5]
            elif chunk in (0, 2, 5):
                col = or_r[4]
            elif chunk in (3, 8):
                col = or_r[3]
            elif chunk in (1, 6):
                col = rd[3]
            elif chunk == 4:
                col = or_r[2]
            else:
                col = or_r[1]
            img.putpixel((x, y), col)

    # Extra hot ember fissures & dark coal crevices so the coal bed reads crisply at 1x
    coal_accents = [
        (11, 8, or_r[5]), (12, 8, yl[5]), (14, 7, or_r[4]), (16, 8, yl[5]),
        (17, 9, or_r[5]), (13, 10, yl[5]), (18, 10, or_r[4]), (10, 9, or_r[4]),
        (20, 9, or_r[4]), (15, 9, rd[2]), (12, 9, or_r[0]), (17, 8, or_r[0]),
        (14, 10, or_r[4]), (19, 8, rd[3]), (9, 10, rd[2]), (21, 10, or_r[2]),
    ]
    for ax, ay, acol in coal_accents:
        put_px(img, ax, ay, acol)

    # 5. Side & front peeled upper iron plates curling outward around the coal bed
    # Left-front peeled plate curling out to x=1
    draw_iron_plate(
        [(1, 10), (3, 7), (7, 8), (7, 12), (4, 14), (1, 13)],
        lambda x, y, m: ku[6] if y <= 9 and x <= 4 else (ku[5] if y <= 11 else ku[2]),
    )
    # Right-front peeled plate curling out to x=30
    draw_iron_plate(
        [(24, 8), (28, 7), (30, 10), (30, 13), (27, 14), (24, 12)],
        lambda x, y, m: ku[4] if y <= 9 else (ku[3] if y <= 11 else ku[1]),
    )
    # Front-left peeled flap curling forward (left of central split)
    draw_iron_plate(
        [(7, 11), (14, 11), (14, 14), (10, 15), (7, 14)],
        lambda x, y, m: ku[5] if y == 12 else (ku[4] if x <= 11 else ku[3]),
    )
    # Front-right peeled flap curling forward (right of central split)
    draw_iron_plate(
        [(17, 11), (24, 11), (24, 14), (21, 15), (17, 14)],
        lambda x, y, m: ku[4] if y == 12 else (ku[3] if x <= 20 else ku[2]),
    )

    # Glowing orange coals visible directly through the front split V-gap (x=15..16, y=11..14)
    split_glow = [
        (15, 11, or_r[5]), (16, 11, or_r[4]),
        (15, 12, or_r[4]), (16, 12, or_r[3]),
        (15, 13, or_r[2]), (16, 13, rd[2]),
        (15, 14, or_r[0]), (16, 14, ku[0]),
    ]
    for gx, gy, gcol in split_glow:
        put_px(img, gx, gy, gcol)

    # 6. First and second stubby feet (front-left and front-right)
    foot_front_left = [
        ".040",
        "0540",
        "0530",
        "0420",
        "0320",
        ".00.",
    ]
    stamp_grid(img, 4, 22, foot_front_left, iron_legend)

    foot_front_right = [
        "0430",
        "0430",
        "0320",
        "0320",
        "0210",
        ".00.",
    ]
    stamp_grid(img, 19, 23, foot_front_right, iron_legend)

    # 7. Square ash drawer pulled forward in 3/4 view (showing ash bed + square front face + knob)
    ash_drawer = [
        "..00000000",
        ".041111120",
        "05AaAea310",
        "05aAsa4210",
        "0555544010",
        "0443332010",
        "043653200.",
        "03311220..",
        "03222210..",
        ".000000...",
    ]
    stamp_grid(img, 8, 18, ash_drawer, iron_legend)

    return img


def validate_sprite(sprite_id: str, img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-stacked-shield-blanks": draw_stacked_shield_blanks(),
        "fa-brass-samovar-shell": draw_brass_samovar_shell(),
        "fa-splayed-barrel-stove": draw_splayed_barrel_stove(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img, (32, 32))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()