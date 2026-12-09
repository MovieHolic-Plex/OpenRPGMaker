import math
import os
import pathlib
import random
import sys
from PIL import Image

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
VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}
TRANSPARENT = (0, 0, 0, 0)


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_rect(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    col: tuple[int, int, int, int],
) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put_px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put_px(img, x, y, col)


def draw_carpenters_square(
    img: Image.Image, x_leg: int, y_top: int, x_arm_end: int, y_slot: int
) -> None:
    st = PAL["steel"]

    # Vertical broad leg rising out of oak rack slot
    # Width = 7px: x_leg .. x_leg+6 (includes 1px 3D right side bevel)
    for y in range(y_top + 6, y_slot + 1):
        put_px(img, x_leg, y, st[0])
        # Left lit edge
        put_px(img, x_leg + 1, y, st[5] if y < y_slot - 3 else st[4])
        # Broad front steel blade
        base_mid = st[4] if (y - y_top) < 12 else st[3]
        put_px(img, x_leg + 2, y, base_mid)
        put_px(img, x_leg + 3, y, st[3] if (y - y_top) > 16 else st[4])
        # Ruler graduation ticks along inner right edge of vertical blade
        if (y - y_top) % 4 == 0:
            put_px(img, x_leg + 3, y, st[1])
            put_px(img, x_leg + 4, y, st[1])
        elif (y - y_top) % 2 == 0:
            put_px(img, x_leg + 4, y, st[2])
        else:
            put_px(img, x_leg + 4, y, st[3])
        # 1px right-side 3D thickness plane
        put_px(img, x_leg + 5, y, st[2] if y < y_top + 14 else st[1])
        # Right outline
        put_px(img, x_leg + 6, y, st[0])

    # Horizontal right-angle arm (height = 7px: y_top .. y_top+6)
    # Top outline
    hline(img, x_leg + 1, x_arm_end - 1, y_top, st[0])
    put_px(img, x_leg, y_top + 1, st[0])

    # 2px visible 3/4 top thickness plane (y_top+1 .. y_top+2)
    for x in range(x_leg + 1, x_arm_end):
        t_frac = (x - x_leg) / max(1, (x_arm_end - x_leg))
        top_c1 = st[6] if t_frac < 0.55 else st[5]
        top_c2 = st[5] if t_frac < 0.65 else st[4]
        put_px(img, x, y_top + 1, top_c1)
        put_px(img, x, y_top + 2, top_c2)
    # Specular corner highlight on 90-degree shoulder
    put_px(img, x_leg + 1, y_top + 1, st[6])
    put_px(img, x_leg + 2, y_top + 1, st[6])
    put_px(img, x_leg + 1, y_top + 2, st[6])

    # 3px broad front face of horizontal arm (y_top+3 .. y_top+5)
    vline(img, x_leg, y_top + 2, y_top + 6, st[0])
    for x in range(x_leg + 1, x_arm_end - 1):
        dx = x - x_leg
        # Upper bevel separation under top plane
        put_px(img, x, y_top + 3, st[4] if dx < 6 else st[3])
        # Mid broad steel face
        put_px(img, x, y_top + 4, st[5] if dx == 1 else (st[4] if dx < 10 else st[3]))
        # Lower edge with ruler graduation ticks
        if dx >= 6 and dx % 4 == 0:
            put_px(img, x, y_top + 4, st[2])
            put_px(img, x, y_top + 5, st[1])
        elif dx >= 6 and dx % 2 == 0:
            put_px(img, x, y_top + 5, st[2])
        else:
            put_px(img, x, y_top + 5, st[4] if dx == 1 else st[3])

    # Stamped corner joint square & bright rivet at right-angle corner
    put_px(img, x_leg + 2, y_top + 4, st[6])
    put_px(img, x_leg + 3, y_top + 4, st[2])
    put_px(img, x_leg + 3, y_top + 5, st[2])

    # Right end 3D thickness face & right outline of arm
    for y in range(y_top + 2, y_top + 6):
        put_px(img, x_arm_end - 1, y, st[2] if y <= y_top + 3 else st[1])
    vline(img, x_arm_end, y_top + 1, y_top + 6, st[0])

    # Bottom outline of horizontal arm meeting vertical leg at crisp 90-deg corner
    hline(img, x_leg + 6, x_arm_end - 1, y_top + 6, st[0])
    # Crisp inner corner shadow pixel
    put_px(img, x_leg + 5, y_top + 6, st[1])


def make_smiths_length_rack() -> Image.Image:
    # 32x48 px: Three broad steel carpenter's squares in a low oak slot rack
    img = Image.new("RGBA", (32, 48), TRANSPARENT)
    wd = PAL["wood"]
    ink = PAL["ink"]

    # Soft opaque contact shadow under the oak rack (shifted slightly bottom-right)
    hline(img, 4, 29, 46, ink[1])
    hline(img, 5, 28, 46, ink[0])
    hline(img, 3, 30, 45, ink[1])
    hline(img, 4, 29, 45, ink[0])
    put_px(img, 30, 44, ink[1])
    put_px(img, 30, 43, ink[1])

    # Low oak slot rack (x=2..29, y=30..45)
    # Central slotted oak bed top plane (x=5..26, y=31..39)
    hline(img, 5, 26, 31, wd[0])
    fill_rect(img, 6, 32, 25, 39, wd[5])
    # Subtle top-left highlight & right-side shading on bed top plane
    fill_rect(img, 6, 32, 11, 38, wd[6])
    fill_rect(img, 21, 32, 25, 39, wd[4])

    # Three dark routed kerf slots across the oak top plane (y=32, y=35, y=38)
    for y_slot in (32, 35, 38):
        hline(img, 6, 24, y_slot, wd[0])
        put_px(img, 25, y_slot, wd[1])
        if y_slot + 1 <= 39:
            hline(img, 6, 23, y_slot + 1, wd[6])
            hline(img, 20, 24, y_slot + 1, wd[5])

    # Front apron face of central oak bed (y=40..44, recessed 1px above feet)
    hline(img, 6, 25, 40, wd[4])
    hline(img, 6, 13, 40, wd[5])
    hline(img, 6, 25, 41, wd[3])
    hline(img, 6, 25, 42, wd[3])
    # Wood grain streaks on front apron
    hline(img, 8, 12, 41, wd[4])
    hline(img, 15, 21, 42, wd[2])
    hline(img, 6, 25, 43, wd[2])
    hline(img, 17, 25, 43, wd[1])
    hline(img, 6, 25, 44, wd[0])

    # Left and right thick oak end-cheeks / feet (x=2..5 and x=26..29, y=30..45)
    for side_x0, is_left in ((2, True), (26, False)):
        x1 = side_x0 + 3
        # Outlines
        hline(img, side_x0 + 1, x1 - 1, 30, wd[0])
        vline(img, side_x0, 31, 44, wd[0])
        vline(img, x1, 31, 44, wd[0])
        hline(img, side_x0 + 1, x1 - 1, 45, wd[0])
        # Top plane of cheek (y=31..37)
        fill_rect(img, side_x0 + 1, 31, x1 - 1, 37, wd[5] if is_left else wd[4])
        hline(img, side_x0 + 1, x1 - 1, 31, wd[6] if is_left else wd[5])
        if is_left:
            vline(img, side_x0 + 1, 31, 37, wd[6])
        # Front bevel & front face of cheek (y=38..44)
        hline(img, side_x0 + 1, x1 - 1, 38, wd[6] if is_left else wd[5])
        fill_rect(img, side_x0 + 1, 39, x1 - 1, 43, wd[3] if is_left else wd[2])
        hline(img, side_x0 + 1, x1 - 1, 44, wd[1])
        # Joinery mortise peg on front of each cheek
        put_px(img, side_x0 + 1, 41, wd[5] if is_left else wd[4])
        put_px(img, side_x0 + 2, 41, wd[1])

    # Draw the 3 broad steel carpenter's squares back-to-front for stepped silhouette
    # 1. Back (tallest) in slot y=32
    draw_carpenters_square(img, x_leg=4, y_top=2, x_arm_end=22, y_slot=32)
    # 2. Middle (medium) in slot y=35
    draw_carpenters_square(img, x_leg=9, y_top=11, x_arm_end=26, y_slot=35)
    # 3. Front (shortest) in slot y=38
    draw_carpenters_square(img, x_leg=14, y_top=20, x_arm_end=29, y_slot=38)

    # Re-seat slot base contact pixels so steel blades sink cleanly into the oak kerfs
    for x_s, y_s in ((4, 32), (9, 35), (14, 38)):
        hline(img, x_s, x_s + 6, y_s + 1, wd[6])
        put_px(img, x_s + 6, y_s + 1, wd[4])

    return img


def make_forge_spark_hood() -> Image.Image:
    # 32x32 px: Hemispherical iron mesh spark cover rim-down, thick ribs, lifting loop, dark copper band
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    kuro = PAL["kuro"]
    st = PAL["steel"]
    cop = PAL["floorwood"]
    ink = PAL["ink"]

    cx, cy = 15.5, 20.8
    rx_dome = 13.3
    hz_dome = 13.8
    alpha = math.radians(36.0)
    sin_a, cos_a = math.sin(alpha), math.cos(alpha)

    # Soft opaque contact shadow ellipse underneath bottom-right of base rim
    for y in range(14, 31):
        for x in range(2, 31):
            dx_s = (x - 16.3) / 13.8
            dy_s = (y - 21.8) / 8.2
            d2 = dx_s * dx_s + dy_s * dy_s
            if d2 <= 1.0:
                put_px(img, x, y, ink[0] if d2 < 0.84 else ink[1])

    # Raycast 3D hemisphere surface for every pixel
    hit_map: dict[tuple[int, int], tuple[float, float, float, float, float]] = {}
    a_coef = (cos_a * cos_a) / (rx_dome * rx_dome) + (sin_a * sin_a) / (hz_dome * hz_dome)

    for sy in range(32):
        for sx in range(32):
            dx = sx - cx
            if abs(dx) > rx_dome:
                continue
            dy = sy - cy
            cap_a = 1.0 - (dx * dx) / (rx_dome * rx_dome)
            b_coef = dy * sin_a * cos_a * (1.0 / (rx_dome * rx_dome) - 1.0 / (hz_dome * hz_dome))
            c_coef = (
                (dy * dy * sin_a * sin_a) / (rx_dome * rx_dome)
                + (dy * dy * cos_a * cos_a) / (hz_dome * hz_dome)
                - cap_a
            )
            disc = b_coef * b_coef - a_coef * c_coef
            if disc < 0.0:
                continue
            t_front = (-b_coef + math.sqrt(disc)) / a_coef
            wy = dy * sin_a + t_front * cos_a
            wz = -dy * cos_a + t_front * sin_a
            if wz >= -0.15:
                wz_clamped = max(0.0, wz)
                r_xy = math.hypot(dx, wy)
                phi = math.atan2(wy, dx)
                hit_map[(sx, sy)] = (dx, wy, wz_clamped, r_xy, phi)

    # Light direction from top-left-front
    lx, ly, lz = -0.58, 0.24, 0.78
    l_norm = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / l_norm, ly / l_norm, lz / l_norm

    # 8 thick ribs evenly spaced around the crown, rotated 22.5 deg for dramatic 3/4 curves
    rib_angles = [math.radians(-157.5 + 45.0 * k) for k in range(8)]
    copper_z_top = 3.85
    collar_r = 3.55

    # Classify each hit pixel into material: "copper", "collar", "rib", "mesh"
    mat_map: dict[tuple[int, int], str] = {}
    rib_dist_map: dict[tuple[int, int], tuple[float, float]] = {}

    for pos, (wx, wy, wz, r_xy, phi) in hit_map.items():
        # Distance to nearest meridian rib
        best_d = 999.0
        signed_d = 0.0
        for ra in rib_angles:
            dphi = (phi - ra + math.pi) % (2.0 * math.pi) - math.pi
            if abs(dphi) < 1.2:
                arc_d = r_xy * abs(math.sin(dphi))
                if arc_d < best_d:
                    best_d = arc_d
                    signed_d = r_xy * math.sin(dphi)
        rib_dist_map[pos] = (best_d, signed_d)

        if wz <= copper_z_top:
            mat_map[pos] = "copper"
        elif r_xy <= collar_r:
            mat_map[pos] = "collar"
        elif best_d <= 1.48:
            mat_map[pos] = "rib"
        else:
            mat_map[pos] = "mesh"

    # Render dome materials with per-material dark ramp outlines
    for (sx, sy), (wx, wy, wz, r_xy, phi) in hit_map.items():
        mat = mat_map[(sx, sy)]
        best_d, signed_d = rib_dist_map[(sx, sy)]

        # Surface normal on ellipsoid
        nx = wx / (rx_dome * rx_dome)
        ny = wy / (rx_dome * rx_dome)
        nz = wz / (hz_dome * hz_dome)
        nn = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nx, ny, nz = nx / nn, ny / nn, nz / nn
        illum = nx * lx + ny * ly + nz * lz

        is_outer_edge = any(
            (sx + ox, sy + oy) not in hit_map for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )

        if mat == "copper":
            is_band_top = any(
                mat_map.get((sx + ox, sy + oy), "copper") != "copper"
                and (sx + ox, sy + oy) in hit_map
                for ox, oy in ((0, -1), (-1, 0), (1, 0))
            )
            if is_outer_edge:
                col = cop[0]
            elif is_band_top:
                col = cop[0] if illum < 0.15 else cop[1]
            else:
                # Rivet under each rib on the copper band
                if best_d <= 0.85 and 1.2 <= wz <= 2.7:
                    col = cop[5] if illum > 0.05 else cop[3]
                elif wz >= 2.85:
                    # Upper bevel lip of copper band
                    col = cop[5] if illum > 0.35 else (cop[4] if illum > 0.0 else cop[2])
                else:
                    if illum > 0.38:
                        col = cop[4]
                    elif illum > 0.12:
                        col = cop[3]
                    elif illum > -0.18:
                        col = cop[2]
                    else:
                        col = cop[1]
            put_px(img, sx, sy, col)

        elif mat == "collar":
            is_collar_edge = any(
                mat_map.get((sx + ox, sy + oy)) == "mesh"
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_outer_edge or is_collar_edge:
                col = st[0]
            elif illum > 0.55:
                col = st[5]
            elif illum > 0.25:
                col = st[4]
            else:
                col = st[2]
            put_px(img, sx, sy, col)

        elif mat == "rib":
            if is_outer_edge or best_d > 1.02:
                # Outline of thick steel rib against mesh
                col = st[0] if (is_outer_edge or signed_d > 0) else st[1]
            else:
                if illum > 0.52:
                    col = st[6] if best_d < 0.45 else st[5]
                elif illum > 0.22:
                    col = st[4]
                elif illum > -0.08:
                    col = st[3]
                else:
                    col = st[2]
            put_px(img, sx, sy, col)

        else:
            # Woven iron wire mesh interior
            if is_outer_edge:
                col = kuro[0]
            else:
                is_wire = ((sx + sy) % 2) == 0
                if is_wire:
                    if illum > 0.55:
                        col = kuro[6]
                    elif illum > 0.30:
                        col = kuro[5]
                    elif illum > 0.05:
                        col = kuro[4]
                    elif illum > -0.20:
                        col = kuro[3]
                    else:
                        col = kuro[2]
                else:
                    # Dark mesh aperture holes
                    col = kuro[1] if illum > 0.32 else kuro[0]
            put_px(img, sx, sy, col)

    # Hand-pixelled forged iron lifting loop rising from central apex collar (x=11..20, y=2..10)
    # Collar base bolster (y=9..10, x=13..18)
    hline(img, 13, 18, 10, st[0])
    hline(img, 13, 18, 9, st[3])
    put_px(img, 13, 9, st[0])
    put_px(img, 18, 9, st[0])
    put_px(img, 14, 9, st[5])

    # Outer & inner silhouette of broad forged lifting ring (y=2..8, x=11..20)
    ring_pixels = {
        # Top arch (y=2..3)
        (13, 2): st[0], (14, 2): st[0], (15, 2): st[0], (16, 2): st[0], (17, 2): st[0], (18, 2): st[0],
        (12, 3): st[0], (13, 3): st[6], (14, 3): st[6], (15, 3): st[5], (16, 3): st[5], (17, 3): st[4], (18, 3): st[3], (19, 3): st[0],
        # Upper ring sides & inner top outline (y=4)
        (11, 4): st[0], (12, 4): st[6], (13, 4): st[4], (14, 4): st[0], (15, 4): st[0], (16, 4): st[0], (17, 4): st[0], (18, 4): st[4], (19, 4): st[2], (20, 4): st[0],
        # Mid ring sides with open hole x=14..17 (y=5..6)
        (11, 5): st[0], (12, 5): st[5], (13, 5): st[0], (18, 5): st[0], (19, 5): st[3], (20, 5): st[0],
        (11, 6): st[0], (12, 6): st[5], (13, 6): st[0], (18, 6): st[0], (19, 6): st[3], (20, 6): st[0],
        # Lower inward curve into collar (y=7..8)
        (12, 7): st[0], (13, 7): st[4], (14, 7): st[0], (17, 7): st[0], (18, 7): st[2], (19, 7): st[0],
        (13, 8): st[0], (14, 8): st[4], (15, 8): st[0], (16, 8): st[0], (17, 8): st[2], (18, 8): st[0],
    }
    # Clear open hole pixels above the dome horizon so background shows through lifting loop
    for hy in (5, 6):
        for hx in range(14, 18):
            if (hx, hy) not in hit_map:
                put_px(img, hx, hy, TRANSPARENT)

    for (rx, ry), col in ring_pixels.items():
        put_px(img, rx, ry, col)

    return img


def draw_copper_lid_with_handle(img: Image.Image, cx: float, cy: float) -> None:
    cop = PAL["orange"]

    # Lid normal facing up-left-viewer for true 3/4 top-down tilted disc
    nx_p, ny_p, nz_p = -0.55, -0.60, 0.58
    n_len = math.sqrt(nx_p * nx_p + ny_p * ny_p + nz_p * nz_p)
    nx_p, ny_p, nz_p = nx_p / n_len, ny_p / n_len, nz_p / n_len

    # Orthonormal basis (u, w) in the lid's plane
    u_len = math.hypot(ny_p, -nx_p)
    ux, uy, uz = -ny_p / u_len, nx_p / u_len, 0.0
    # Ensure u points up-right (ux > 0, uy < 0)
    if ux < 0:
        ux, uy = -ux, -uy
    wx = ny_p * uz - nz_p * uy
    wy = nz_p * ux - nx_p * uz
    wz = nx_p * uy - ny_p * ux

    r_outer = 10.1
    r_dome = 7.3
    h_dome = 3.5

    # Light from top-left-viewer
    lx, ly, lz = -0.60, -0.62, 0.50
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ll, ly / ll, lz / ll

    lid_hits: dict[tuple[int, int], tuple[str, float, float]] = {}

    # Raycast tilted disc flange + central raised copper dome along +Z (toward viewer)
    for sy in range(2, 29):
        for sx in range(2, 46):
            dx = sx - cx
            dy = sy - cy

            # Check intersection with central raised copper dome first (bulges toward +n)
            # Approximate exact ray-dome hit via fixed-point iteration along viewing ray z
            best_hit = None

            # Flat disc plane z: (dx)*nx_p + (dy)*ny_p + z*nz_p = 0
            z_plane = -(dx * nx_p + dy * ny_p) / nz_p
            cu = dx * ux + dy * uy + z_plane * uz
            cw = dx * wx + dy * wy + z_plane * wz
            r_plane = math.hypot(cu, cw)

            # Iterative refinement for convex spherical/ellipsoidal dome cap:
            # Point P = (dx, dy, z) = c_u * u + c_w * w + h * n, with (c_u^2+c_w^2)/r_dome^2 + (h/h_dome)^2 = 1, h >= 0
            z_cur = z_plane + 2.0
            dome_found = False
            for _ in range(8):
                h_val = dx * nx_p + dy * ny_p + z_cur * nz_p
                du_val = dx * ux + dy * uy + z_cur * uz
                dw_val = dx * wx + dy * wy + z_cur * wz
                r2_norm = (du_val * du_val + dw_val * dw_val) / (r_dome * r_dome)
                if r2_norm <= 1.0:
                    h_target = h_dome * math.sqrt(max(0.0, 1.0 - r2_norm))
                    # Adjust z_cur so h_val -> h_target
                    z_next = z_cur + (h_target - h_val) / nz_p
                    if abs(z_next - z_cur) < 1e-3:
                        z_cur = z_next
                        dome_found = True
                        break
                    z_cur = z_next
                else:
                    break

            if dome_found:
                du_val = dx * ux + dy * uy + z_cur * uz
                dw_val = dx * wx + dy * wy + z_cur * wz
                r_d = math.hypot(du_val, dw_val)
                if r_d <= r_dome:
                    h_val = max(0.05, h_dome * math.sqrt(max(0.0, 1.0 - (r_d / r_dome) ** 2)))
                    # Normal on dome in (u, w, n) coords
                    gu = du_val / (r_dome * r_dome)
                    gw = dw_val / (r_dome * r_dome)
                    gn = h_val / (h_dome * h_dome)
                    snx = gu * ux + gw * wx + gn * nx_p
                    sny = gu * uy + gw * wy + gn * ny_p
                    snz = gu * uz + gw * wz + gn * nz_p
                    snl = math.sqrt(snx * snx + sny * sny + snz * snz) or 1.0
                    illum = (snx * lx + sny * ly + snz * lz) / snl
                    best_hit = ("dome", illum, r_d)

            if best_hit is None:
                if r_plane <= r_outer:
                    # Flat outer copper flange rim
                    # Slight rolled bevel near outer edge
                    edge_t = (r_plane - r_dome) / max(0.1, (r_outer - r_dome))
                    rad_ux = (cu * ux + cw * wx) / max(0.1, r_plane)
                    rad_uy = (cu * uy + cw * wy) / max(0.1, r_plane)
                    rad_uz = (cu * uz + cw * wz) / max(0.1, r_plane)
                    bevel = 0.45 if edge_t > 0.65 else (-0.25 if edge_t < 0.22 else 0.0)
                    snx = nx_p + bevel * rad_ux
                    sny = ny_p + bevel * rad_uy
                    snz = nz_p + bevel * rad_uz
                    snl = math.sqrt(snx * snx + sny * sny + snz * snz) or 1.0
                    illum = (snx * lx + sny * ly + snz * lz) / snl
                    best_hit = ("flange", illum, r_plane)
                else:
                    # Check 1.4px back-edge rolled rim thickness shifted along -n
                    z_back = -(dx * nx_p + dy * ny_p + 1.35) / nz_p
                    cu_b = dx * ux + dy * uy + z_back * uz
                    cw_b = dx * wx + dy * wy + z_back * wz
                    r_back = math.hypot(cu_b, cw_b)
                    if r_back <= r_outer:
                        best_hit = ("rim_side", -0.2, r_back)

            if best_hit is not None:
                lid_hits[(sx, sy)] = best_hit

    # Subtle 1px drop shadow onto any previously drawn overlapping lid on the right/back edge
    for (sx, sy) in lid_hits:
        for ox, oy in ((1, 0), (1, 1)):
            nb = (sx + ox, sy + oy)
            if nb not in lid_hits and 0 <= nb[0] < 48 and 0 <= nb[1] < 32:
                cur_px = img.getpixel(nb)
                if cur_px[3] == 255 and (cur_px[0], cur_px[1], cur_px[2]) in {
                    (c[0], c[1], c[2]) for c in cop
                }:
                    put_px(img, nb[0], nb[1], cop[1] if cur_px != cop[0] else cop[0])

    # Render lid pixels with dark copper ramp outline
    for (sx, sy), (part, illum, rad) in lid_hits.items():
        is_outline = any(
            (sx + ox, sy + oy) not in lid_hits for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            col = cop[0]
        elif part == "rim_side":
            col = cop[1]
        elif part == "flange":
            # Crisp crease ring right around the dome base
            is_dome_seam = any(
                lid_hits.get((sx + ox, sy + oy), ("", 0.0, 0.0))[0] == "dome"
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_dome_seam:
                col = cop[1] if illum < 0.55 else cop[2]
            elif illum > 0.76:
                col = cop[5]
            elif illum > 0.56:
                col = cop[4]
            elif illum > 0.34:
                col = cop[3]
            else:
                col = cop[2]
        else:
            # Polished copper dome shading
            if illum > 0.87:
                col = cop[5]
            elif illum > 0.68:
                col = cop[4]
            elif illum > 0.44:
                col = cop[3]
            elif illum > 0.18:
                col = cop[2]
            else:
                col = cop[1]
        put_px(img, sx, sy, col)

    # Broad riveted copper strap loop handle arching up-left & breaking disc outline
    icx, icy = int(round(cx)), int(round(cy))
    # Relative pixel map (dx, dy) -> copper shade index (0=outline, 1..5=copper)
    # Outer grip strap sits at dx=-9..-3, dy=-11..-4 (3-4px outside the upper-left rim!),
    # leaving an untouched open window inside the loop at (-5,-5), (-4,-6), (-3,-7), (-6,-4)!
    handle_rel: list[tuple[int, int, int]] = [
        # Riveted mounting pads on the dome: lower-left pad (-5..-3, -1..+1) & upper-right pad (0..+2, -6..-4)
        (-5, 1, 0), (-4, 1, 0), (-3, 1, 0),
        (-5, 0, 0), (-4, 0, 5), (-3, 0, 2), (-2, 0, 0),
        (-6, -1, 0), (-5, -1, 4), (-4, -1, 3), (-3, -1, 0),
        (0, -3, 0), (1, -3, 0), (2, -3, 0),
        (-1, -4, 0), (0, -4, 3), (1, -4, 5), (2, -4, 2), (3, -4, 0),
        (-1, -5, 0), (0, -5, 4), (1, -5, 3), (2, -5, 0),
        # Lower-left handle leg rising up-left across & past rim
        (-7, -2, 0), (-6, -2, 4), (-5, -2, 3), (-4, -2, 0),
        (-8, -3, 0), (-7, -3, 5), (-6, -3, 3), (-5, -3, 0),
        (-9, -4, 0), (-8, -4, 5), (-7, -4, 4), (-6, -4, 0),
        (-10, -5, 0), (-9, -5, 5), (-8, -5, 4), (-7, -5, 0),
        # Upper-right handle leg rising up-left across & past rim
        (-2, -6, 0), (-1, -6, 4), (0, -6, 3), (1, -6, 0),
        (-3, -7, 0), (-2, -7, 5), (-1, -7, 3), (0, -7, 0),
        (-4, -8, 0), (-3, -8, 5), (-2, -8, 4), (-1, -8, 0),
        (-5, -9, 0), (-4, -9, 5), (-3, -9, 4), (-2, -9, 0),
        # Broad outer arched strap connecting (-9,-5) to (-3,-10) with bright top-left gleam
        (-10, -6, 0), (-9, -6, 5), (-8, -6, 4), (-7, -6, 0),
        (-9, -7, 0), (-8, -7, 5), (-7, -7, 4), (-6, -7, 0),
        (-8, -8, 0), (-7, -8, 5), (-6, -8, 4), (-5, -8, 0),
        (-7, -9, 0), (-6, -9, 5), (-5, -9, 4),
        (-6, -10, 0), (-5, -10, 5), (-4, -10, 4), (-3, -10, 0),
        (-5, -11, 0), (-4, -11, 0),
    ]
    for hdx, hdy, c_idx in handle_rel:
        put_px(img, icx + hdx, icy + hdy, cop[c_idx])


def make_copper_cauldron_lid_rack() -> Image.Image:
    # 48x32 px: Three domed copper cauldron lids standing edgewise in a low timber cradle
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    tm = PAL["soil"]
    ink = PAL["ink"]

    # Soft opaque contact shadow under the low timber cradle
    hline(img, 4, 45, 30, ink[1])
    hline(img, 5, 44, 30, ink[0])
    hline(img, 3, 46, 29, ink[1])
    hline(img, 4, 45, 29, ink[0])
    put_px(img, 46, 28, ink[1])

    # 1. Back rail & divider cleats of the low timber cradle (drawn behind the lids)
    # Back horizontal beam (x=3..44, y=17..22)
    hline(img, 4, 43, 17, tm[0])
    hline(img, 4, 43, 18, tm[4])
    hline(img, 4, 20, 18, tm[5])
    hline(img, 4, 43, 19, tm[3])
    fill_rect(img, 4, 20, 43, 22, tm[1])
    # Dark cradle trough interior floor (y=21..23)
    fill_rect(img, 5, 21, 42, 23, tm[0])

    # Back portions of left & right timber end-posts (x=2..6, x=41..45)
    for px0 in (2, 41):
        hline(img, px0 + 1, px0 + 3, 16, tm[0])
        vline(img, px0, 17, 22, tm[0])
        vline(img, px0 + 4, 17, 22, tm[0])
        fill_rect(img, px0 + 1, 17, px0 + 3, 19, tm[5] if px0 == 2 else tm[4])
        fill_rect(img, px0 + 1, 20, px0 + 3, 22, tm[2])

    # Internal wooden divider cleats between slots
    for dx0 in (17, 27):
        vline(img, dx0, 18, 23, tm[0])
        vline(img, dx0 + 1, 18, 23, tm[4])
        vline(img, dx0 + 2, 18, 23, tm[2])
        vline(img, dx0 + 3, 18, 23, tm[0])

    # 2. Three overlapping domed copper cauldron lids with broad loop handles
    # Drawn left-to-right so each tilted disc cleanly overlaps the back rim of the one to its left
    draw_copper_lid_with_handle(img, cx=14.5, cy=14.8)
    draw_copper_lid_with_handle(img, cx=24.5, cy=14.8)
    draw_copper_lid_with_handle(img, cx=34.5, cy=14.8)

    # 3. Front timber cradle rail & notched end-cheeks locking the lower rims of the 3 lids
    # Front horizontal beam (x=5..42, y=22..28)
    hline(img, 5, 42, 22, tm[0])
    # 2px visible 3/4 top plane of front timber rail (y=23..24)
    hline(img, 5, 42, 23, tm[5])
    hline(img, 28, 42, 23, tm[4])
    hline(img, 5, 42, 24, tm[4])
    # Subtle cradle slot notches along back lip of front rail where the 3 lids sit
    for nx0 in (8, 18, 28):
        hline(img, nx0, nx0 + 6, 23, tm[3])
        put_px(img, nx0 - 1, 23, tm[5])
        put_px(img, nx0 + 7, 23, tm[2])

    # Front face of front timber rail (y=25..27) + bottom outline & center support foot
    hline(img, 5, 42, 25, tm[3])
    hline(img, 5, 42, 26, tm[2])
    # Timber grain streaks
    hline(img, 9, 15, 25, tm[4])
    hline(img, 20, 26, 26, tm[1])
    hline(img, 31, 38, 25, tm[2])
    hline(img, 5, 42, 27, tm[1])
    hline(img, 5, 42, 28, tm[0])

    # Center low timber support block/foot (x=22..25, y=28..29)
    fill_rect(img, 22, 27, 25, 28, tm[2])
    hline(img, 22, 25, 29, tm[0])
    put_px(img, 21, 28, tm[0])
    put_px(img, 26, 28, tm[0])

    # Left and right front end-posts & sloping cradle side cheeks (x=2..6 and x=41..45, y=19..29)
    for px0, is_left in ((2, True), (41, False)):
        vline(img, px0, 19, 28, tm[0])
        vline(img, px0 + 4, 21, 28, tm[0])
        hline(img, px0 + 1, px0 + 3, 29, tm[0])
        # Sloping 3/4 top plane of side cheek connecting back post to front post (y=19..22)
        put_px(img, px0 + 1, 19, tm[5] if is_left else tm[4])
        put_px(img, px0 + 2, 19, tm[4])
        put_px(img, px0 + 3, 19, tm[0])
        hline(img, px0 + 1, px0 + 3, 20, tm[5] if is_left else tm[4])
        hline(img, px0 + 1, px0 + 3, 21, tm[5] if is_left else tm[4])
        hline(img, px0 + 1, px0 + 3, 22, tm[4] if is_left else tm[3])
        # Front face of corner post (y=23..28)
        fill_rect(img, px0 + 1, 23, px0 + 3, 27, tm[3] if is_left else tm[2])
        hline(img, px0 + 1, px0 + 3, 23, tm[5] if is_left else tm[4])
        if is_left:
            vline(img, px0 + 1, 23, 26, tm[4])
        hline(img, px0 + 1, px0 + 3, 28, tm[1])
        # Wooden joinery dowel pin on front post
        put_px(img, px0 + 2, 25, tm[5] if is_left else tm[4])
        put_px(img, px0 + 2, 26, tm[1])

    return img


def validate_and_save(
    img: Image.Image, expected_size: tuple[int, int], out_path: pathlib.Path
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{out_path.name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{out_path.name}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    opaque_pixels = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{out_path.name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_pixels += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{out_path.name}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_pixels == 0:
        raise ValueError(f"{out_path.name}: image has no opaque pixels")

    img.save(str(out_path), format="PNG")


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python generate_sprites.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    base_path = pathlib.Path(out_dir)

    sprites = [
        ("fa-smiths-length-rack", (32, 48), make_smiths_length_rack()),
        ("fa-forge-spark-hood", (32, 32), make_forge_spark_hood()),
        ("fa-copper-cauldron-lid-rack", (48, 32), make_copper_cauldron_lid_rack()),
    ]

    for sprite_id, size, image in sprites:
        out_file = pathlib.Path(os.path.join(str(base_path), f"{sprite_id}.png"))
        validate_and_save(image, size, out_file)


if __name__ == "__main__":
    main()