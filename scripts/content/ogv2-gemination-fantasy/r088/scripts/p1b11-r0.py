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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class SpriteCanvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set_px(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get_px(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        self.draw.rectangle([x0, y0, x1, y1], fill=color)

    def apply_core_with_outline(
        self,
        core_map: dict[tuple[int, int], tuple[int, int, int, int]],
        outline_color: tuple[int, int, int, int],
        skip_outline_pred=None,
    ) -> None:
        outline_pts = set()
        for (x, y) in core_map:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < self.w and 0 <= ny < self.h and (nx, ny) not in core_map:
                    if skip_outline_pred is None or not skip_outline_pred(nx, ny):
                        outline_pts.add((nx, ny))
        for (ox, oy) in outline_pts:
            self.set_px(ox, oy, outline_color)
        for (cx, cy), col in core_map.items():
            self.set_px(cx, cy, col)


def catmull_rom_tube(
    ctrl_pts: list[tuple[float, float, float]], samples_per_seg: int = 40
) -> list[tuple[float, float, float, float]]:
    n = len(ctrl_pts)
    pts = [ctrl_pts[0]] + ctrl_pts + [ctrl_pts[-1]]
    out = []
    total_segs = n - 1
    for i in range(1, n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for s in range(samples_per_seg + (1 if i == n - 1 else 0)):
            t = s / samples_per_seg
            t2 = t * t
            t3 = t2 * t
            vals = []
            for k in range(3):
                v = 0.5 * (
                    (2.0 * p1[k])
                    + (-p0[k] + p2[k]) * t
                    + (2.0 * p0[k] - 5.0 * p1[k] + 4.0 * p2[k] - p3[k]) * t2
                    + (-p0[k] + 3.0 * p1[k] - 3.0 * p2[k] + p3[k]) * t3
                )
                vals.append(v)
            g_t = ((i - 1) + t) / max(1, total_segs)
            out.append((vals[0], vals[1], vals[2], g_t))
    return out


def hash2d(x: int, y: int, seed: int = 7) -> float:
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def draw_shadow_ellipse(
    canvas: SpriteCanvas, cx: float, cy: float, rx: float, ry: float
) -> None:
    outer = PAL["pavement"][0]
    inner = PAL["asphalt"][0]
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if 0 <= x < canvas.w and 0 <= y < canvas.h:
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 0.52:
                    canvas.set_px(x, y, inner)
                elif d <= 1.0:
                    canvas.set_px(x, y, outer)


def build_pepper_topiary() -> Image.Image:
    c = SpriteCanvas(32, 48)
    stone = PAL["stone"]
    soil = PAL["soil"]
    wood = PAL["wood"]
    fol = PAL["foliage"]

    # 1. Soft opaque contact shadows under pot and overhanging hooked tip
    draw_shadow_ellipse(c, 13.0, 43.2, 9.5, 2.7)
    draw_shadow_ellipse(c, 25.5, 43.3, 3.0, 1.3)

    # 2. Low stone pot (3/4 view: clear top plane + tapered lower bowl + carved rim)
    pot_cx = 13.0
    pot_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(32, 44):
        for x in range(4, 23):
            in_pot = False
            is_rim = False
            # Rim collar (extruded 3/4 ellipse y=32..38)
            for ry_off in (0.0, 0.7, 1.4, 2.0):
                d_rim = ((x - pot_cx) / 7.6) ** 2 + ((y - (34.2 + ry_off)) / 2.4) ** 2
                if d_rim <= 1.0:
                    in_pot = True
                    is_rim = True
                    break
            # Lower tapered pot body (y=36..43)
            if not in_pot and y >= 36:
                t_body = min(1.0, max(0.0, (y - 36.0) / 5.5))
                cur_rx = 6.7 - 1.1 * t_body
                if y <= 41 and abs(x - pot_cx) <= cur_rx:
                    in_pot = True
                d_bot = ((x - pot_cx) / 5.6) ** 2 + ((y - 41.2) / 2.2) ** 2
                if d_bot <= 1.0:
                    in_pot = True

            if not in_pot:
                continue

            nx = (x - pot_cx) / 7.6
            # Top plane of pot rim
            d_top = ((x - pot_cx) / 7.6) ** 2 + ((y - 34.2) / 2.4) ** 2
            if d_top <= 1.0:
                d_soil = ((x - pot_cx) / 5.9) ** 2 + ((y - 34.4) / 1.55) ** 2
                if d_soil <= 1.0:
                    # Soil inside pot
                    if d_soil > 0.72 and y < 34.5:
                        pot_core[(x, y)] = soil[0]
                    elif abs(x - pot_cx) <= 2.3 and abs(y - 34.3) <= 0.9:
                        pot_core[(x, y)] = soil[1]
                    elif nx < -0.15 or hash2d(x, y, 3) > 0.55:
                        pot_core[(x, y)] = soil[3]
                    else:
                        pot_core[(x, y)] = soil[2]
                else:
                    # Stone rim top lip
                    if nx < -0.35 and y <= 34:
                        pot_core[(x, y)] = stone[6]
                    elif nx < 0.25:
                        pot_core[(x, y)] = stone[5]
                    elif nx < 0.65:
                        pot_core[(x, y)] = stone[4]
                    else:
                        pot_core[(x, y)] = stone[3]
            elif is_rim:
                # Rim vertical front face
                if nx < -0.45:
                    pot_core[(x, y)] = stone[5]
                elif nx < 0.15:
                    pot_core[(x, y)] = stone[4]
                elif nx < 0.55:
                    pot_core[(x, y)] = stone[3]
                else:
                    pot_core[(x, y)] = stone[2]
            else:
                # Lower pot front face with dark shadow groove right under rim
                d_under_rim = ((x - pot_cx) / 7.6) ** 2 + ((y - 37.1) / 2.4) ** 2
                if d_under_rim <= 1.08:
                    pot_core[(x, y)] = stone[1] if nx >= 0.0 else stone[2]
                else:
                    if nx < -0.42:
                        col = stone[4]
                    elif nx < 0.12:
                        col = stone[3]
                    elif nx < 0.52:
                        col = stone[2]
                    else:
                        col = stone[1]
                    # Subtle stone texture block line
                    if y == 40 and x in (9, 10, 15, 16):
                        col = stone[1] if col == stone[2] else stone[2]
                    pot_core[(x, y)] = col

    c.apply_core_with_outline(pot_core, stone[0])

    # 3. Single exposed wooden trunk rising out of soil into the chili topiary
    trunk_pts = catmull_rom_tube(
        [
            (13.0, 34.2, 1.9),
            (12.7, 30.0, 1.45),
            (13.0, 26.5, 1.45),
            (13.4, 23.5, 1.8),
        ],
        samples_per_seg=25,
    )
    trunk_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(23, 36):
        for x in range(10, 17):
            best_d = 999.0
            best_dx = 0.0
            for sx, sy, sr, _ in trunk_pts:
                d = math.hypot(x - sx, y - sy) / sr
                if d < best_d:
                    best_d = d
                    best_dx = (x - sx) / sr
            if best_d <= 1.0 and y <= 34:
                if y <= 26:
                    # Cast shadow under foliage belly
                    trunk_core[(x, y)] = wood[1] if best_dx >= -0.1 else wood[2]
                else:
                    if best_dx < -0.35:
                        trunk_core[(x, y)] = wood[5]
                    elif best_dx < 0.15:
                        trunk_core[(x, y)] = wood[4] if (y % 3 != 0) else wood[3]
                    elif best_dx < 0.55:
                        trunk_core[(x, y)] = wood[2]
                    else:
                        trunk_core[(x, y)] = wood[1]

    c.apply_core_with_outline(
        trunk_core,
        wood[0],
        skip_outline_pred=lambda ox, oy: oy >= 35,
    )

    # 4. Dense shrub clipped into a plump curved chili shape with hooked green tip past pot side
    chili_pts = catmull_rom_tube(
        [
            (10.5, 9.5, 6.0),
            (11.3, 15.2, 5.8),
            (14.2, 20.2, 4.7),
            (19.2, 22.0, 3.4),
            (23.8, 21.3, 2.35),
            (27.2, 19.0, 1.55),
            (28.7, 16.3, 1.05),
            (27.6, 14.3, 0.80),
        ],
        samples_per_seg=45,
    )

    chili_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(1, 28):
        for x in range(1, 31):
            best_d = 999.0
            best_sample = None
            for sx, sy, sr, gt in chili_pts:
                d = math.hypot(x - sx, y - sy) / sr
                if d < best_d:
                    best_d = d
                    best_sample = (sx, sy, sr, gt)

            if best_sample is None:
                continue
            sx, sy, sr, gt = best_sample
            # Subtle leafy tufts on plump body, razor-clean taper on hooked tip
            tuft = (hash2d(x // 2, y // 2, 11) - 0.5) * (0.14 if gt < 0.65 else 0.0)
            in_chili = best_d <= (1.0 + tuft)

            # Small clipped topiary calyx crown nub at top-left shoulder
            in_calyx = (x in (9, 10, 11) and y in (2, 3)) or (x == 10 and y == 4)

            if not (in_chili or in_calyx):
                continue

            if in_calyx and y <= 3:
                chili_core[(x, y)] = fol[5] if x <= 10 else fol[3]
                continue
            if y == 4 and x in (8, 9, 10, 11, 12) and best_d > 0.72:
                # Sheared crease under chili crown cap
                chili_core[(x, y)] = fol[2]
                continue

            dx = (x - sx) / max(0.8, sr)
            dy = (y - sy) / max(0.8, sr)
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx + dy * dy)))
            # Top-left 3/4 lighting + leafy cluster modulation
            light = (-0.52 * dx) + (-0.64 * dy) + (0.56 * nz)
            cluster = (hash2d(x, y, 19) - 0.5) * 0.22 + (hash2d(x // 2, y // 2, 23) - 0.5) * 0.18
            val = light + cluster

            if val > 0.72:
                col = fol[6]
            elif val > 0.44:
                col = fol[5]
            elif val > 0.18:
                col = fol[4]
            elif val > -0.08:
                col = fol[3]
            elif val > -0.34:
                col = fol[2]
            else:
                col = fol[1]

            # Ensure hooked tip pixels read crisply with bright top ridge
            if gt > 0.80:
                col = fol[5] if dy < 0.0 else fol[3]
            chili_core[(x, y)] = col

    # Explicit crisp hooked tip pixels reaching x=29 (past pot side x=22)
    chili_core[(28, 14)] = fol[5]
    chili_core[(27, 14)] = fol[6]
    chili_core[(29, 16)] = fol[4]
    chili_core[(29, 17)] = fol[3]

    c.apply_core_with_outline(chili_core, fol[0])
    return c.img


def build_spilling_pea_pitcher() -> Image.Image:
    c = SpriteCanvas(32, 32)
    yel = PAL["yellow"]
    cha = PAL["cha"]
    fol = PAL["foliage"]

    # 1. Ground contact shadows under horizontal pitcher and spilling pods
    draw_shadow_ellipse(c, 11.5, 24.8, 9.2, 2.4)
    draw_shadow_ellipse(c, 23.8, 27.2, 6.2, 2.3)

    # 2. Loop handle uppermost + yellow clay pitcher lying on its broad side
    pitcher_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}

    # Loop handle arch points above upper contour
    handle_pts = catmull_rom_tube(
        [
            (8.8, 12.0, 1.15),
            (9.2, 6.8, 1.10),
            (12.8, 4.6, 1.10),
            (16.2, 6.8, 1.10),
            (16.4, 13.0, 1.15),
        ],
        samples_per_seg=30,
    )
    for y in range(3, 14):
        for x in range(7, 19):
            best_d = 999.0
            best_dy = 0.0
            best_dx = 0.0
            for sx, sy, sr, _ in handle_pts:
                d = math.hypot(x - sx, y - sy) / sr
                if d < best_d:
                    best_d = d
                    best_dx = (x - sx) / sr
                    best_dy = (y - sy) / sr
            if best_d <= 1.0:
                if best_dy < -0.25 and best_dx < 0.35:
                    pitcher_core[(x, y)] = yel[5]
                elif best_dy < 0.25:
                    pitcher_core[(x, y)] = yel[4]
                elif best_dy < 0.60:
                    pitcher_core[(x, y)] = yel[3]
                else:
                    pitcher_core[(x, y)] = yel[2]

    # Pitcher broad horizontal body + neck + flared open mouth
    body_profile = catmull_rom_tube(
        [
            (3.5, 17.2, 3.3),
            (6.2, 17.4, 5.4),
            (10.0, 17.6, 6.3),
            (13.8, 18.0, 5.2),
            (16.5, 18.3, 3.8),
            (19.5, 18.6, 4.7),
        ],
        samples_per_seg=30,
    )

    for y in range(10, 26):
        for x in range(2, 23):
            best_d = 999.0
            best_s = None
            for sx, sy, sr, gt in body_profile:
                # Flatten resting underside slightly on ground, 3/4 ellipse at mouth
                rx_scale = 0.55 if gt > 0.85 else 0.85
                ry_scale = 0.94 if (y > sy) else 1.0
                d = math.hypot((x - sx) / rx_scale, (y - sy) / ry_scale) / sr
                if d < best_d:
                    best_d = d
                    best_s = (sx, sy, sr, gt)

            # Flared mouth ellipse + top-front pouring spout lip
            d_mouth = ((x - 19.8) / 2.2) ** 2 + ((y - 18.6) / 4.8) ** 2
            d_spout = ((x - 21.0) / 1.6) ** 2 + ((y - 14.8) / 1.4) ** 2

            if best_d > 1.0 and d_mouth > 1.0 and d_spout > 1.0:
                continue

            sy_ref = best_s[1] if best_s else 18.2
            sr_ref = best_s[2] if best_s else 4.8
            dy = (y - sy_ref) / max(1.0, sr_ref)

            # Top plane (35-40% height) brightly lit, front/bottom shaded
            if dy < -0.58:
                col = yel[4]
            elif dy < -0.25:
                col = yel[5] if (5 <= x <= 14) else yel[4]
            elif dy < 0.15:
                col = yel[3]
            elif dy < 0.52:
                col = yel[2]
            else:
                col = yel[1]

            # Decorative clay wheel-thrown rings curving along 3D cylinder
            ring1_x = round(5.2 + 0.8 * (1.0 - dy * dy))
            ring2_x = round(15.6 + 0.7 * (1.0 - dy * dy))
            if x == ring1_x or x == ring2_x:
                col = yel[2] if col in (yel[4], yel[5]) else yel[1]

            # Bright flared mouth rim highlight
            if d_mouth <= 1.0 or d_spout <= 1.0:
                col = yel[5] if dy < -0.1 else (yel[4] if dy < 0.35 else yel[2])

            pitcher_core[(x, y)] = col

    # Dark open mouth cavity inside 3/4 rim ellipse
    for y in range(14, 24):
        for x in range(18, 23):
            d_cav = ((x - 20.3) / 1.45) ** 2 + ((y - 18.7) / 3.6) ** 2
            if d_cav <= 1.0:
                pitcher_core[(x, y)] = cha[0] if x <= 20 else yel[0]

    c.apply_core_with_outline(pitcher_core, yel[0])

    # 3. Two swollen green pea pods spilling distinctly out of the open mouth
    def render_pea_pod(
        spine_ctrl: list[tuple[float, float, float]],
        pea_bumps: list[tuple[float, float, float]],
        tip_pt: tuple[int, int],
    ) -> None:
        spine = catmull_rom_tube(spine_ctrl, samples_per_seg=30)
        pod_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}
        for y in range(12, 31):
            for x in range(18, 31):
                best_d = 999.0
                best_dy = 0.0
                for sx, sy, sr, _ in spine:
                    d = math.hypot(x - sx, y - sy) / sr
                    if d < best_d:
                        best_d = d
                        best_dy = (y - sy) / max(0.8, sr)

                # Union with swollen spherical pea bulges
                bump_val = -1.0
                bump_light = 0.0
                min_bump_dist = 99.0
                for bx, by, br in pea_bumps:
                    bd = math.hypot(x - bx, y - by) / br
                    if bd < min_bump_dist:
                        min_bump_dist = bd
                    if bd <= 1.0:
                        bdx = (x - bx) / br
                        bdy = (y - by) / br
                        bnz = math.sqrt(max(0.0, 1.0 - bdx * bdx - bdy * bdy))
                        bl = (-0.50 * bdx) + (-0.62 * bdy) + (0.60 * bnz)
                        if bl > bump_light or bump_val < 0:
                            bump_light = bl
                        bump_val = max(bump_val, 1.0 - bd)

                if best_d > 1.0 and bump_val < 0.0:
                    continue

                if bump_val >= 0.0:
                    if bump_light > 0.72:
                        col = fol[6]
                    elif bump_light > 0.40:
                        col = fol[5]
                    elif bump_light > 0.10:
                        col = fol[4]
                    elif bump_light > -0.20:
                        col = fol[3]
                    else:
                        col = fol[2]
                    # Subtle pinch crease valley between adjacent swollen peas
                    near_count = sum(
                        1 for bx, by, br in pea_bumps if math.hypot(x - bx, y - by) <= br * 1.06
                    )
                    if near_count >= 2 and bump_light < 0.48:
                        col = fol[2] if best_dy >= 0 else fol[3]
                else:
                    if best_dy < -0.35:
                        col = fol[5]
                    elif best_dy < 0.15:
                        col = fol[4]
                    elif best_dy < 0.55:
                        col = fol[3]
                    else:
                        col = fol[2]

                pod_core[(x, y)] = col

        pod_core[tip_pt] = fol[5]
        c.apply_core_with_outline(
            pod_core,
            fol[0],
            skip_outline_pred=lambda ox, oy: ox <= 19 and 16 <= oy <= 22,
        )

    # Pod 1: upper-back swollen pea pod spilling rightward
    render_pea_pod(
        [(19.6, 17.5, 1.35), (23.0, 17.1, 1.55), (26.5, 17.6, 1.45), (29.0, 16.9, 0.85)],
        [(22.0, 17.2, 2.05), (24.7, 17.3, 2.05), (27.2, 17.6, 1.85)],
        (29, 17),
    )

    # Pod 2: lower-foreground swollen pea pod spilling forward-right
    render_pea_pod(
        [(19.5, 20.3, 1.35), (22.2, 23.3, 1.60), (25.5, 25.8, 1.55), (28.6, 25.5, 0.85)],
        [(21.5, 22.6, 2.05), (24.2, 24.8, 2.15), (26.8, 25.8, 1.95)],
        (29, 25),
    )

    # 4. Re-assert front-left clay mouth rim overlapping the emerging pod bases
    for y in range(15, 23):
        rx_front = round(18.5 - 0.5 * math.sin(((y - 15) / 7.0) * math.pi))
        c.set_px(rx_front, y, yel[5] if y <= 18 else yel[4])
        c.set_px(rx_front + 1, y, yel[4] if y <= 18 else yel[3])

    return c.img


def build_rhubarb_leaf_sunshade() -> Image.Image:
    c = SpriteCanvas(32, 48)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    pink = PAL["pink"]
    fol = PAL["foliage"]

    # 1. Soft opaque contact shadows under square back foot and shaded front stool
    draw_shadow_ellipse(c, 22.2, 35.8, 6.8, 2.1)
    draw_shadow_ellipse(c, 11.2, 43.4, 8.6, 2.7)

    # 2. Square wooden foot at the back (strict 3/4 horizontal block, top + front face)
    c.rect(17, 29, 27, 29, wood[0])
    c.rect(16, 30, 28, 36, wood[0])
    # Top plane (y=30..33)
    for y in range(30, 34):
        for x in range(17, 28):
            if y == 33:
                col = wood[6] if x <= 21 else wood[5]
            else:
                col = wood[5] if (x + y * 2) % 5 != 0 else wood[4]
                if x >= 25:
                    col = wood[4]
            # Socket ambient shadow around stalk base (22.2, 31.5)
            if math.hypot(x - 22.2, y - 31.5) <= 2.9:
                col = wood[2]
            c.set_px(x, y, col)
    # Front thickness vertical face (y=34..35)
    for y in (34, 35):
        for x in range(17, 28):
            if x <= 20:
                col = wood[3] if y == 34 else wood[2]
            elif x <= 24:
                col = wood[2]
            else:
                col = wood[1]
            c.set_px(x, y, col)

    # 3. Thick red rhubarb stalk curving all the way down the back to the square wooden foot
    stalk_pts = catmull_rom_tube(
        [
            (18.0, 7.5, 1.85),
            (23.2, 8.6, 1.85),
            (26.7, 13.8, 1.85),
            (27.1, 20.2, 1.85),
            (25.4, 26.5, 1.95),
            (22.2, 31.5, 2.15),
        ],
        samples_per_seg=35,
    )
    stalk_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(5, 34):
        for x in range(16, 31):
            best_d = 999.0
            best_dx = 0.0
            best_dy = 0.0
            for sx, sy, sr, _ in stalk_pts:
                d = math.hypot(x - sx, y - sy) / sr
                if d < best_d:
                    best_d = d
                    best_dx = (x - sx) / sr
                    best_dy = (y - sy) / sr
            if best_d <= 1.0 and y <= 32:
                # Ribbed red rhubarb petiole shading
                rib = (-0.55 * best_dx) + (-0.55 * best_dy)
                if rib > 0.35:
                    col = red[5]
                elif rib > 0.05:
                    col = red[4]
                elif rib > -0.30:
                    col = red[3]
                elif rib > -0.62:
                    col = red[2]
                else:
                    col = red[1]
                stalk_core[(x, y)] = col

    c.apply_core_with_outline(
        stalk_core,
        red[0],
        skip_outline_pred=lambda ox, oy: oy >= 32 and 19 <= ox <= 25,
    )

    # 4. Low round stool shaded underneath the leaf canopy (cedar wood)
    # Three short sturdy legs first
    legs_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for lx0, ly1, shade_bias in ((5, 43, 0), (10, 44, 0), (15, 43, -1)):
        for y in range(39, ly1 + 1):
            for dx in (0, 1):
                idx = max(1, (3 if dx == 0 else 2) + shade_bias - (1 if y <= 40 else 0))
                legs_core[(lx0 + dx, y)] = cedar[idx]
    c.apply_core_with_outline(legs_core, cedar[0])

    # Round stool top plane + thick front apron
    stool_cx = 11.0
    stool_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(32, 41):
        for x in range(4, 19):
            d_top = ((x - stool_cx) / 6.2) ** 2 + ((y - 35.2) / 2.5) ** 2
            in_apron = False
            for ay_off in (0.8, 1.5, 2.2):
                if ((x - stool_cx) / 6.2) ** 2 + ((y - (35.2 + ay_off)) / 2.5) ** 2 <= 1.0:
                    in_apron = True
                    break
            if d_top > 1.0 and not in_apron:
                continue

            nx = (x - stool_cx) / 6.2
            if d_top <= 1.0:
                # Top plane of round seat, partially shaded on back/right by rhubarb canopy
                in_canopy_shade = (x + (38 - y) * 1.2) > 13.8
                if not in_canopy_shade:
                    col = cedar[5] if (nx < -0.45 and y <= 35) else cedar[4]
                else:
                    col = cedar[3] if ((x + y) % 3 != 0) else cedar[2]
                # Subtle round wood grain ring
                if 0.42 <= d_top <= 0.58 and col == cedar[4]:
                    col = cedar[3]
                stool_core[(x, y)] = col
            else:
                # Front apron thickness of round seat
                if nx < -0.42:
                    stool_core[(x, y)] = cedar[4]
                elif nx < 0.12:
                    stool_core[(x, y)] = cedar[3]
                elif nx < 0.52:
                    stool_core[(x, y)] = cedar[2]
                else:
                    stool_core[(x, y)] = cedar[1]

    c.apply_core_with_outline(stool_core, cedar[0])

    # 5. Broad scalloped rhubarb leaf sunshade canopy (3/4 tilted dome + red veins)
    lobes = [
        (12.0, 11.6, 7.6, 6.2),   # central broad dome
        (15.5, 4.8, 3.6, 2.5),    # top-back lobe above cleft
        (10.5, 5.0, 4.4, 2.9),    # upper-left-back scallop
        (5.8, 7.8, 4.0, 2.9),     # upper-left scallop
        (4.2, 12.4, 3.4, 2.8),    # far-left scallop
        (5.8, 16.8, 3.9, 2.9),    # front-left apex scallop
        (10.8, 18.8, 4.3, 2.9),   # front-center scallop
        (16.2, 18.0, 4.0, 2.8),   # front-right scallop
        (20.2, 14.5, 3.4, 2.7),   # right scallop
        (20.6, 10.6, 2.9, 2.3),   # basal-right lobe below cleft
    ]

    veins = [
        ((18.0, 7.5), (6.0, 16.2), 1.35),   # primary central rhubarb midrib
        ((15.2, 9.5), (10.5, 5.5), 0.75),   # upper-left secondary vein
        ((12.4, 11.6), (5.2, 11.2), 0.75),  # mid-left secondary vein
        ((13.8, 10.5), (16.0, 17.5), 0.75), # front-right secondary vein
        ((10.2, 13.2), (11.0, 18.2), 0.70), # front-center secondary vein
    ]

    def seg_dist(px: float, py: float, a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
        vx, vy = b[0] - a[0], b[1] - a[1]
        wx, wy = px - a[0], py - a[1]
        l2 = vx * vx + vy * vy
        t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2)) if l2 > 0 else 0.0
        proj_x, proj_y = a[0] + t * vx, a[1] + t * vy
        return math.hypot(px - proj_x, py - proj_y), t

    leaf_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(1, 24):
        for x in range(1, 25):
            # Carve cordate basal notch around (20.8, 6.8) where stalk joins
            d_notch = ((x - 21.0) / 3.0) ** 2 + ((y - 6.6) / 2.0) ** 2
            if d_notch < 1.0 and not (17 <= x <= 19 and 7 <= y <= 8):
                continue

            max_lobe_v = -1.0
            for lx, ly, lrx, lry in lobes:
                d = ((x - lx) / lrx) ** 2 + ((y - ly) / lry) ** 2
                if d <= 1.0:
                    max_lobe_v = max(max_lobe_v, 1.0 - d)

            if max_lobe_v < 0.0:
                continue

            # Check distance to radiating rhubarb veins
            min_vein_ratio = 99.0
            vein_idx = -1
            vein_t = 0.0
            for idx, (va, vb, vr) in enumerate(veins):
                dist, vt = seg_dist(x, y, va, vb)
                eff_r = vr * (1.05 - 0.45 * vt)
                ratio = dist / max(0.45, eff_r)
                if ratio < min_vein_ratio:
                    min_vein_ratio = ratio
                    vein_idx = idx
                    vein_t = vt

            if min_vein_ratio <= 0.95:
                # Red/pink rhubarb midrib and branching veins
                if vein_idx == 0 and vein_t < 0.55:
                    col = red[4] if (y <= 11) else red[3]
                elif vein_idx == 0:
                    col = pink[3]
                else:
                    col = pink[3] if vein_t > 0.35 else red[3]
                leaf_core[(x, y)] = col
                continue

            # 3D leaf dome normal + crinkled pillow puffing between veins
            dx = (x - 11.8) / 10.5
            dy = (y - 11.2) / 9.8
            dome_light = (-0.48 * dx) + (-0.58 * dy) + 0.45
            pillow = min(0.28, (min_vein_ratio - 1.0) * 0.16)
            crinkle = (hash2d(x // 2, y // 2, 31) - 0.5) * 0.16
            val = dome_light + pillow + crinkle

            # Darker tucked crease right alongside veins and drooping front scallops
            if min_vein_ratio <= 1.45 and dy > -0.2:
                val -= 0.24
            if max_lobe_v < 0.18 and y >= 15:
                val -= 0.26

            if val > 0.74:
                col = fol[6]
            elif val > 0.48:
                col = fol[5]
            elif val > 0.22:
                col = fol[4]
            elif val > -0.02:
                col = fol[3]
            elif val > -0.26:
                col = fol[2]
            else:
                col = fol[1]

            leaf_core[(x, y)] = col

    c.apply_core_with_outline(
        leaf_core,
        fol[0],
        skip_outline_pred=lambda ox, oy: 18 <= ox <= 20 and 7 <= oy <= 9,
    )

    # Seamless red petiole bridge from stalk into central midrib through basal notch
    c.set_px(18, 7, red[4])
    c.set_px(19, 7, red[4])
    c.set_px(18, 8, red[3])
    c.set_px(19, 8, red[3])

    return c.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-pepper-topiary", (32, 48), build_pepper_topiary()),
        ("fa-garden-spilling-pea-pitcher", (32, 32), build_spilling_pea_pitcher()),
        ("fa-garden-rhubarb-leaf-sunshade", (32, 48), build_rhubarb_leaf_sunshade()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()