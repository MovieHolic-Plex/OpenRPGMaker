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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


P = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in P.values() for c in cols}


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def pset(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), col)

    def pget(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.img.getpixel((x, y))
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.draw.rectangle([x0, y0, x1, y1], fill=col)

    def commit_region(
        self,
        pixel_map: dict[tuple[int, int], tuple[int, int, int, int]],
        outline_col: tuple[int, int, int, int],
        skip_outline=None,
    ) -> None:
        for (x, y), col in pixel_map.items():
            if not (0 <= x < self.w and 0 <= y < self.h):
                continue
            is_edge = (
                (x - 1, y) not in pixel_map
                or (x + 1, y) not in pixel_map
                or (x, y - 1) not in pixel_map
                or (x, y + 1) not in pixel_map
            )
            if is_edge and not (skip_outline and skip_outline(x, y)):
                self.pset(x, y, outline_col)
            else:
                self.pset(x, y, col)


def draw_contact_shadow(
    cv: Canvas, cx: float, cy: float, rx: float, ry: float
) -> None:
    k0, k1 = P["kuro"][0], P["kuro"][1]
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.58:
                cv.pset(x, y, k0)
            elif d <= 1.0:
                cv.pset(x, y, k1)


def dist_to_segment(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> tuple[float, float]:
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(px - ax, py - ay), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    proj_x = ax + t * vx
    proj_y = ay + t * vy
    return math.hypot(px - proj_x, py - proj_y), t


def build_willow_moon_guitar() -> Image.Image:
    cv = Canvas(32, 48)
    W = P["wood"]
    M = P["moss"]
    F = P["foliage"]
    D = P["darkwood"]
    CE = P["cedar"]
    CR = P["cream"]
    Y = P["yellow"]

    # 1. Soft opaque ground contact shadow
    draw_contact_shadow(cv, 15.5, 44.0, 11.4, 2.3)

    # 2. Drooping willow fronds behind fork arms
    left_fronds = [
        [(3, 21), (2, 23), (1, 26), (1, 29), (2, 32)],
        [(5, 22), (4, 25), (3, 28), (3, 32), (4, 35)],
    ]
    right_fronds = [
        [(28, 22), (29, 24), (30, 27), (30, 30), (29, 33)],
        [(26, 23), (27, 26), (28, 29), (28, 33), (27, 36)],
    ]
    for pts in left_fronds:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                px = round(x0 + (x1 - x0) * s / steps)
                py = round(y0 + (y1 - y0) * s / steps)
                shade = F[5] if py < 27 else (F[4] if py < 31 else F[3])
                cv.pset(px, py, shade)
                cv.pset(px + 1, py, F[2] if py > 29 else F[3])
                if cv.pget(px - 1, py)[3] == 0:
                    cv.pset(px - 1, py, F[0])
                if py == y1 and i == len(pts) - 2:
                    cv.pset(px, py + 1, F[0])
    for pts in right_fronds:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                px = round(x0 + (x1 - x0) * s / steps)
                py = round(y0 + (y1 - y0) * s / steps)
                shade = F[4] if py < 27 else (F[3] if py < 31 else F[2])
                cv.pset(px, py, shade)
                cv.pset(px - 1, py, F[1])
                if cv.pget(px + 1, py)[3] == 0:
                    cv.pset(px + 1, py, F[0])
                if py == y1 and i == len(pts) - 2:
                    cv.pset(px, py + 1, F[0])

    # 3. Low willow fork stand (3/4 top-down hollowed saddle, limbs, gnarled root base)
    willow_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    left_branch = [(12.0, 39.0), (8.0, 34.0), (5.5, 27.0), (5.2, 20.5)]
    right_branch = [(19.0, 39.0), (23.0, 34.0), (25.5, 27.5), (25.8, 21.5)]
    roots = [
        ((10.5, 40.5), (5.5, 43.8), 2.3),
        ((15.0, 41.0), (14.5, 45.0), 2.5),
        ((20.5, 40.5), (25.5, 43.8), 2.3),
    ]

    for y in range(18, 47):
        for x in range(2, 30):
            in_shape = False
            local_nx = 0.0
            is_top_plane = False

            # Trunk & 3/4 hollowed fork saddle
            d_saddle = ((x - 15.5) / 8.8) ** 2 + ((y - 36.5) / 3.8) ** 2
            if d_saddle <= 1.0:
                in_shape = True
                is_top_plane = True
                local_nx = (x - 15.5) / 8.8

            # Trunk cylinder below saddle
            if 36 <= y <= 43:
                half_w = 7.4 + (y - 36) * 0.35
                if abs(x - 15.5) <= half_w:
                    in_shape = True
                    local_nx = (x - 15.5) / half_w

            # Left limb segments
            for i in range(len(left_branch) - 1):
                ax, ay = left_branch[i]
                bx, by = left_branch[i + 1]
                dist, t = dist_to_segment(x, y, ax, ay, bx, by)
                rad = 2.7 - 0.35 * (i + t)
                if dist <= rad:
                    in_shape = True
                    cx_seg = ax + t * (bx - ax)
                    local_nx = (x - cx_seg) / max(1.0, rad)
                    if i == len(left_branch) - 2 and y <= 21.5:
                        is_top_plane = True

            # Right limb segments
            for i in range(len(right_branch) - 1):
                ax, ay = right_branch[i]
                bx, by = right_branch[i + 1]
                dist, t = dist_to_segment(x, y, ax, ay, bx, by)
                rad = 2.7 - 0.35 * (i + t)
                if dist <= rad:
                    in_shape = True
                    cx_seg = ax + t * (bx - ax)
                    local_nx = (x - cx_seg) / max(1.0, rad)
                    if i == len(right_branch) - 2 and y <= 22.5:
                        is_top_plane = True

            # Root flares
            for (ax, ay), (bx, by), r0 in roots:
                dist, t = dist_to_segment(x, y, ax, ay, bx, by)
                rad = r0 * (1.0 - 0.32 * t)
                if dist <= rad:
                    in_shape = True
                    cx_seg = ax + t * (bx - ax)
                    local_nx = (x - cx_seg) / max(1.0, rad)
                    if y <= ay + (by - ay) * t - 0.4:
                        is_top_plane = True

            if in_shape:
                bark_grain = ((x * 3 + y * 2) % 5 == 0)
                if is_top_plane:
                    if d_saddle <= 0.55 and y >= 35:
                        col = W[1] if x > 16 else W[2]
                    elif local_nx < -0.2:
                        col = W[6] if x < 14 else W[5]
                    elif local_nx < 0.35:
                        col = M[3] if (y >= 34 and (x + y) % 4 == 0) else W[4]
                    else:
                        col = W[3]
                else:
                    if local_nx < -0.45:
                        col = M[3] if (y > 38 and (x + y) % 3 == 0) else W[5]
                    elif local_nx < 0.0:
                        col = W[3] if bark_grain else W[4]
                    elif local_nx < 0.45:
                        col = W[2] if bark_grain else W[3]
                    else:
                        col = W[1]
                willow_map[(x, y)] = col

    cv.commit_region(willow_map, W[0])

    # Top cut highlights on the two willow fork branch tips (3/4 top planes)
    cv.pset(4, 19, W[5])
    cv.pset(5, 19, W[6])
    cv.pset(5, 20, W[5])
    cv.pset(25, 20, W[5])
    cv.pset(26, 20, W[4])
    cv.pset(25, 21, W[4])

    # 4. Moon Guitar body: 3/4 tilted wooden resonator rim + full round ivory soundboard
    rim_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(16, 39):
        for x in range(5, 28):
            d_rim = ((x - 16.1) / 10.2) ** 2 + ((y - 27.6) / 9.7) ** 2
            if d_rim <= 1.0:
                nx = (x - 16.1) / 10.2
                if nx < -0.35:
                    col = CE[4]
                elif nx < 0.15:
                    col = CE[3]
                elif nx < 0.55:
                    col = CE[2]
                else:
                    col = CE[1]
                rim_map[(x, y)] = col
    cv.commit_region(rim_map, CE[0])

    # Full round ivory soundboard (top-facing plane tilted toward viewer)
    face_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    cx_f, cy_f, rx_f, ry_f = 15.5, 25.0, 9.9, 9.4
    for y in range(15, 36):
        for x in range(5, 26):
            dx = (x - cx_f) / rx_f
            dy = (y - cy_f) / ry_f
            d = dx * dx + dy * dy
            if d <= 1.0:
                light = -0.62 * dx - 0.55 * dy
                if d >= 0.78:
                    col = CR[3] if light > 0.1 else CR[2]
                elif light > 0.42:
                    col = CR[6]
                elif light > 0.12:
                    col = CR[5]
                elif light > -0.22:
                    col = CR[4]
                elif light > -0.52:
                    col = CR[3]
                else:
                    col = CR[2]
                face_map[(x, y)] = col

    cv.commit_region(face_map, CR[0])

    # Soundboard details: crescent moon soundhole, darkwood bridge, saddle pins
    moon_pixels = [
        (10, 22, D[0]), (11, 21, D[0]), (12, 21, D[1]),
        (10, 23, D[0]), (11, 22, D[1]), (10, 24, D[0]),
        (11, 25, D[0]), (12, 25, D[1]),
        (11, 23, CR[5]), (11, 24, CR[4]),
    ]
    for mx, my, mc in moon_pixels:
        cv.pset(mx, my, mc)

    # Bridge on lower soundboard
    for bx in range(12, 20):
        cv.pset(bx, 30, D[3] if bx < 16 else D[2])
        cv.pset(bx, 31, D[0])
    cv.pset(11, 30, D[0])
    cv.pset(20, 30, D[0])
    for sx in (14, 15, 16, 17):
        cv.pset(sx, 30, Y[4] if sx <= 15 else Y[3])
    # Tailpiece pin at bottom rim
    cv.pset(15, 34, D[3])
    cv.pset(16, 34, D[1])
    cv.pset(15, 35, D[0])
    cv.pset(16, 35, D[0])

    # 5. Short dark neck + headstock + two broad tuning pegs on either side
    # Headstock top (3/4 top bevel at y=2..4)
    for hx in range(14, 18):
        cv.pset(hx, 2, D[0])
    row3 = [D[0], D[5], D[4], CR[5], D[3], D[0]]
    row4 = [D[0], D[4], D[3], D[3], D[2], D[0]]
    for idx, col in enumerate(row3):
        cv.pset(13 + idx, 3, col)
    for idx, col in enumerate(row4):
        cv.pset(13 + idx, 4, col)

    # Neck shaft y=5..15 and fretboard extension y=16..19
    for ny in range(5, 16):
        cv.pset(13, ny, D[0])
        cv.pset(18, ny, D[0])
        if ny == 6:
            # Ivory nut
            cv.pset(14, ny, D[3])
            cv.pset(15, ny, CR[5])
            cv.pset(16, ny, CR[4])
            cv.pset(17, ny, D[2])
        elif ny in (8, 11, 13, 15):
            # Frets
            cv.pset(14, ny, D[4])
            cv.pset(15, ny, CR[4])
            cv.pset(16, ny, CR[3])
            cv.pset(17, ny, D[2])
        else:
            cv.pset(14, ny, D[4])
            cv.pset(15, ny, D[3])
            cv.pset(16, ny, D[2])
            cv.pset(17, ny, D[1])

    for fy, is_fret in ((16, False), (17, True), (18, False), (19, True)):
        cv.pset(14, fy, D[1])
        cv.pset(17, fy, D[0])
        if is_fret:
            cv.pset(15, fy, CR[4])
            cv.pset(16, fy, CR[3])
        else:
            cv.pset(15, fy, D[3])
            cv.pset(16, fy, D[2])
    cv.pset(15, 20, D[0])
    cv.pset(16, 20, D[0])

    # Two broad tuning pegs on either side (y=5..7 and y=9..11, 1px air gap at y=8)
    for py0 in (5, 9):
        # Left broad peg (x=7..12)
        cv.pset(7, py0, D[0])
        cv.pset(8, py0, D[4])
        cv.pset(9, py0, D[5])
        cv.pset(10, py0, D[0])

        cv.pset(7, py0 + 1, D[0])
        cv.pset(8, py0 + 1, CE[5])
        cv.pset(9, py0 + 1, CE[4])
        cv.pset(10, py0 + 1, D[3])
        cv.pset(11, py0 + 1, D[4])
        cv.pset(12, py0 + 1, D[2])

        cv.pset(7, py0 + 2, D[0])
        cv.pset(8, py0 + 2, D[1])
        cv.pset(9, py0 + 2, D[2])
        cv.pset(10, py0 + 2, D[0])
        cv.pset(11, py0 + 2, D[0])
        cv.pset(12, py0 + 2, D[0])

        # Right broad peg (x=19..24)
        cv.pset(21, py0, D[0])
        cv.pset(22, py0, D[4])
        cv.pset(23, py0, D[3])
        cv.pset(24, py0, D[0])

        cv.pset(19, py0 + 1, D[1])
        cv.pset(20, py0 + 1, D[3])
        cv.pset(21, py0 + 1, D[2])
        cv.pset(22, py0 + 1, CE[4])
        cv.pset(23, py0 + 1, CE[3])
        cv.pset(24, py0 + 1, D[0])

        cv.pset(19, py0 + 2, D[0])
        cv.pset(20, py0 + 2, D[0])
        cv.pset(21, py0 + 2, D[0])
        cv.pset(22, py0 + 2, D[1])
        cv.pset(23, py0 + 2, D[1])
        cv.pset(24, py0 + 2, D[0])

    # Delicate taut strings over soundboard (preserving luminous ivory clarity)
    for sy in range(21, 30):
        cv.pset(14, sy, CR[3] if sy % 2 == 0 else CR[4])
        cv.pset(17, sy, CR[2] if sy % 2 == 0 else CR[3])
        if sy % 3 == 1:
            cv.pset(15, sy, CR[6])
            cv.pset(16, sy, CR[3])

    # 6. Front willow fork notches & leaf clasp embracing the lower guitar rim
    left_clasp = [
        (5, 31, W[0]), (6, 31, W[5]), (7, 31, W[4]), (8, 31, W[0]),
        (5, 32, W[0]), (6, 32, W[5]), (7, 32, W[4]), (8, 32, W[3]), (9, 32, W[0]),
        (6, 33, W[0]), (7, 33, W[4]), (8, 33, W[3]), (9, 33, W[2]), (10, 33, W[0]),
        (7, 34, M[4]), (8, 34, M[3]), (9, 34, W[2]),
        (6, 35, F[5]), (7, 35, F[4]), (8, 35, F[0]),
    ]
    right_clasp = [
        (23, 32, W[0]), (24, 32, W[4]), (25, 32, W[3]), (26, 32, W[0]),
        (22, 33, W[0]), (23, 33, W[3]), (24, 33, W[2]), (25, 33, W[1]), (26, 33, W[0]),
        (21, 34, W[0]), (22, 34, W[3]), (23, 34, W[2]), (24, 34, W[1]),
        (23, 35, M[2]), (24, 35, F[3]), (25, 35, F[0]),
    ]
    for cx_p, cy_p, cc in left_clasp + right_clasp:
        cv.pset(cx_p, cy_p, cc)

    return cv.img


def build_acorn_bath_stool() -> Image.Image:
    cv = Canvas(32, 32)
    FW = P["floorwood"]
    CR = P["cream"]
    GL = P["glass"]
    CW = P["coolwhite"]
    SO = P["soil"]
    EA = P["earth"]
    W = P["wood"]

    # 1. Soft opaque contact shadow
    draw_contact_shadow(cv, 15.5, 28.0, 11.5, 2.3)

    # 2. Left and Right root feet emerging beneath rough acorn cap
    for side in (-1, 1):
        foot_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
        ax = 15.5 + side * 6.8
        ay = 22.0
        bx = 15.5 + side * 11.0
        by = 27.2
        for y in range(20, 30):
            for x in range(2, 30):
                dist, t = dist_to_segment(x, y, ax, ay, bx, by)
                rad = 2.4 - 0.35 * t
                if dist <= rad:
                    cx_s = ax + t * (bx - ax)
                    cy_s = ay + t * (by - ay)
                    light = -0.6 * ((x - cx_s) / rad) - 0.5 * ((y - cy_s) / rad)
                    if side == 1:
                        light -= 0.25
                    if light > 0.3:
                        col = W[5]
                    elif light > -0.05:
                        col = W[4]
                    elif light > -0.4:
                        col = W[3]
                    else:
                        col = W[2] if side == -1 else W[1]
                    foot_map[(x, y)] = col
        cv.commit_region(foot_map, W[0])

    # 3. Polished chestnut-brown upper acorn shell (smooth glossy barrel)
    shell_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(7, 19):
        t_v = (y - 7.0) / 11.0
        half_w = 11.5 + 0.5 * math.sin(math.pi * t_v)
        for x in range(3, 29):
            if abs(x - 15.5) <= half_w:
                nx = (x - 15.5) / half_w
                if nx < -0.65:
                    col = FW[3]
                elif nx < -0.22:
                    col = FW[5] if -0.52 < nx < -0.32 else FW[4]
                elif nx < 0.22:
                    col = FW[3]
                elif nx < 0.62:
                    col = FW[2]
                elif nx < 0.85:
                    col = FW[1]
                else:
                    col = FW[2]
                shell_map[(x, y)] = col

    cv.commit_region(shell_map, FW[0])

    # Specular polished chestnut lacquer highlight on top-left curve
    cv.pset(8, 12, CR[5])
    cv.pset(8, 13, CR[5])
    cv.pset(9, 13, FW[5])
    cv.pset(9, 14, FW[5])

    # 4. Rough acorn cap wrapped around the lower half (y=13..25)
    cap_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for x in range(3, 29):
        dx = (x - 15.5) / 12.5
        if abs(dx) > 1.0:
            continue
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        scallop = -0.45 if (x % 3 == 1) else 0.0
        y_top = round(13.6 + 2.5 * arc + scallop)
        y_bot = round(15.8 + 9.4 * arc)
        for y in range(y_top, y_bot + 1):
            row = (y - 13) // 2
            sx = (x + (row % 2) * 2) % 3
            sy = (y - 13) % 2
            light = -0.65 * dx + 0.35 * ((19.5 - y) / 6.5)

            if y == y_top + 1:
                # Raised upper lip of the rough cap hugging the acorn
                if light > 0.2:
                    col = EA[5]
                elif light > -0.2:
                    col = EA[3]
                else:
                    col = SO[3]
            else:
                # Cross-hatched knobby cupule scale pattern
                if sy == 1 and sx == 2:
                    col = SO[1] if light > 0.0 else SO[0]
                elif sy == 0 and sx == 0:
                    if light > 0.25:
                        col = EA[5]
                    elif light > -0.15:
                        col = EA[4]
                    else:
                        col = SO[3]
                else:
                    if light > 0.35:
                        col = EA[4]
                    elif light > 0.05:
                        col = EA[2]
                    elif light > -0.25:
                        col = SO[3]
                    else:
                        col = SO[2] if light > -0.5 else SO[1]
            cap_map[(x, y)] = col

    cv.commit_region(cap_map, SO[0])

    # 5. Third (front-center) root foot projecting forward in 3/4 view
    center_foot: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(23, 31):
        for x in range(12, 20):
            dist, t = dist_to_segment(x, y, 15.5, 24.0, 15.5, 28.5)
            rad = 2.45 - 0.15 * t
            if dist <= rad:
                nx = (x - 15.5) / rad
                ny = (y - (24.0 + 4.5 * t)) / rad
                light = -0.6 * nx - 0.45 * ny
                if light > 0.25:
                    col = W[5]
                elif light > -0.1:
                    col = W[4]
                elif light > -0.4:
                    col = W[3]
                else:
                    col = W[1]
                center_foot[(x, y)] = col
    cv.commit_region(
        center_foot,
        W[0],
        skip_outline=lambda px, py: py == 23 and 14 <= px <= 17,
    )
    for px in range(14, 18):
        if (px, 23) in center_foot:
            cv.pset(px, 23, SO[1] if px >= 16 else W[2])

    # 6. 3/4 Top Mouth Rim & Pale Water Inside (approx 38% of object height)
    cx_m, cy_m = 15.5, 7.2
    rx_out, ry_out = 11.6, 5.0
    rx_in, ry_in = 9.2, 3.3

    for y in range(2, 14):
        for x in range(3, 29):
            d_out = ((x - cx_m) / rx_out) ** 2 + ((y - cy_m) / ry_out) ** 2
            if d_out <= 1.0:
                d_in = ((x - cx_m) / rx_in) ** 2 + ((y - (cy_m + 0.15)) / ry_in) ** 2
                # Outer rim silhouette vs front bevel crease
                is_outer_edge = any(
                    ((nx - cx_m) / rx_out) ** 2 + ((ny - cy_m) / ry_out) ** 2 > 1.0
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                )
                if d_in > 1.0:
                    if is_outer_edge:
                        if y <= 8 or x <= 4 or x >= 27:
                            cv.pset(x, y, FW[0])
                        else:
                            # Soft dark chestnut bevel separating front rim lip from smooth barrel
                            cv.pset(x, y, FW[1] if x > 16 else FW[2])
                    else:
                        light = -0.55 * ((x - cx_m) / rx_out) - 0.45 * ((y - cy_m) / ry_out)
                        if y >= 10 and 7 <= x <= 14:
                            col = FW[5]
                        elif light > 0.25:
                            col = FW[5]
                        elif light > -0.15:
                            col = FW[4]
                        else:
                            col = FW[3]
                        cv.pset(x, y, col)
                else:
                    # Inside basin opening: back chestnut wall + pale water
                    is_inner_edge = any(
                        ((nx - cx_m) / rx_in) ** 2 + ((ny - (cy_m + 0.15)) / ry_in) ** 2 > 1.0
                        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                    )
                    if y <= 4 or (y == 5 and abs(x - cx_m) > 7.2):
                        cv.pset(x, y, FW[0] if is_inner_edge else FW[1])
                    elif y == 5:
                        cv.pset(x, y, FW[1] if x > 17 else FW[2])
                    else:
                        # Pale water inside basin (y=6..10)
                        d_w = ((x - 15.5) / 8.8) ** 2 + ((y - 8.1) / 2.6) ** 2
                        if y == 6 and abs(x - 15.5) < 7.5:
                            col = GL[4] if x < 17 else GL[3]
                        elif 0.32 <= d_w <= 0.56 and x < 20:
                            col = CW[4]
                        elif d_w < 0.32:
                            col = GL[6]
                        else:
                            col = GL[6] if x < 16 else GL[5]
                        cv.pset(x, y, col)

    # Crisp pale water surface gleams & meniscus sparkles
    for wx, wy, wc in [
        (10, 7, CW[5]), (11, 7, CW[5]), (12, 7, CW[4]),
        (14, 8, CW[5]), (15, 8, CW[4]),
        (17, 9, CW[5]), (18, 9, CW[4]),
        (9, 8, CW[4]),
    ]:
        cv.pset(wx, wy, wc)

    return cv.img


def build_folded_petal_swing_cradle() -> Image.Image:
    cv = Canvas(48, 32)
    CE = P["cedar"]
    W = P["wood"]
    ST = P["straw"]
    GR = P["green"]
    FO = P["foliage"]
    PK = P["pink"]
    KI = P["kinari"]
    MI = P["midori"]

    # 1. Soft opaque contact shadow under oval puppet stand
    draw_contact_shadow(cv, 23.5, 28.1, 18.8, 2.3)

    # 2. Recessed dark wood base plinth & small bun feet under scalloped apron
    plinth_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for x in range(8, 40):
        dx = (x - 23.5) / 16.5
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        yb = round(25.2 + 3.2 * arc)
        is_foot = (9 <= x <= 12) or (22 <= x <= 25) or (35 <= x <= 38)
        yb_eff = yb + (1 if is_foot else 0)
        for y in range(22, yb_eff + 1):
            plinth_map[(x, y)] = W[3] if (is_foot and x % 4 <= 1) else (W[2] if dx < 0 else W[1])
    cv.commit_region(plinth_map, W[0])

    # 3. Scalloped front panel along the curved front of the low oval puppet stand
    scallop_centers = [8.5, 13.5, 18.5, 23.5, 28.5, 33.5, 38.5]
    panel_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for x in range(6, 42):
        dx = (x - 23.5) / 17.8
        if abs(dx) > 1.0:
            continue
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_top = round(17.2 + 3.7 * arc)

        # Find nearest of the 7 scallops
        best_sc = min(scallop_centers, key=lambda c: abs(x - c))
        sdx = abs(x - best_sc) / 2.65
        lobe = math.sqrt(max(0.0, 1.0 - min(1.0, sdx * sdx)))
        y_bot = round(y_top + 4.1 + 2.2 * lobe)

        for y in range(y_top, y_bot + 1):
            is_rib = sdx > 0.82
            local_lx = (x - best_sc) / 2.65
            global_light = -0.55 * dx - 0.35 * local_lx
            if y == y_top + 1:
                # Golden beaded upper molding under stage lip
                col = ST[5] if dx < -0.2 else (ST[4] if dx < 0.35 else ST[2])
            elif is_rib:
                col = CE[1]
            else:
                if global_light > 0.35:
                    col = CE[6]
                elif global_light > 0.08:
                    col = CE[5]
                elif global_light > -0.22:
                    col = CE[4]
                elif global_light > -0.48:
                    col = CE[3]
                else:
                    col = CE[2]
            panel_map[(x, y)] = col

    cv.commit_region(panel_map, CE[0])

    # 4. Low oval puppet stand top deck & dark-green playing floor (3/4 top plane)
    deck_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    cx_d, cy_d, rx_d, ry_d = 23.5, 17.0, 17.8, 4.3
    for y in range(12, 23):
        for x in range(5, 43):
            d_out = ((x - cx_d) / rx_d) ** 2 + ((y - cy_d) / ry_d) ** 2
            if d_out <= 1.0:
                dx = (x - cx_d) / rx_d
                dy = (y - cy_d) / ry_d
                d_green = ((x - cx_d) / 14.2) ** 2 + ((y - (cy_d - 0.1)) / 3.2) ** 2
                if d_green <= 1.0:
                    # Dark-green horizontal playing floor
                    g_light = -0.5 * dx - 0.4 * dy
                    if d_green > 0.82:
                        col = GR[0]
                    elif g_light > 0.18:
                        col = GR[3]
                    elif g_light > -0.2:
                        col = GR[2]
                    else:
                        col = GR[1]
                else:
                    # Carved oval wooden deck rim
                    r_light = -0.6 * dx - 0.4 * dy
                    if r_light > 0.25:
                        col = CE[6]
                    elif r_light > -0.15:
                        col = CE[5]
                    elif r_light > -0.45:
                        col = CE[4]
                    else:
                        col = CE[3]
                deck_map[(x, y)] = col

    cv.commit_region(deck_map, CE[0])

    # 5. Recessed dark-green playing space alcove & upper carved cradle arch
    alcove_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for x in range(13, 35):
        nx = (x - 23.5) / 10.8
        arch_top = round(4.2 + 2.4 * (nx * nx))
        for y in range(arch_top, 17):
            if y <= arch_top + 1:
                # Carved wooden upper frame arch bridging the petals
                col = CE[5] if nx < -0.2 else (CE[4] if nx < 0.3 else CE[3])
            elif y == arch_top + 2:
                col = FO[0]
            else:
                # Lush dark-green playing space backdrop
                leaf_tex = ((x + y) % 5 == 0)
                if nx < -0.35 or y < 8:
                    col = FO[1]
                elif nx > 0.45:
                    col = GR[0]
                elif -0.25 <= nx <= 0.25 and 9 <= y <= 14:
                    col = GR[2] if not leaf_tex else GR[1]
                else:
                    col = GR[1] if not leaf_tex else FO[1]
            alcove_map[(x, y)] = col

    cv.commit_region(
        alcove_map,
        CE[0],
        skip_outline=lambda px, py: py >= 15 and 14 <= px <= 33,
    )
    # Soft crease where vertical dark-green alcove meets horizontal dark-green playing deck
    for x in range(14, 34):
        cv.pset(x, 15, GR[0] if (x < 16 or x > 31) else FO[1])

    # Tiny gilded crown finial on top arch + delicate golden swing hooks at top edge
    cv.pset(23, 3, CE[0])
    cv.pset(24, 3, CE[0])
    cv.pset(23, 4, ST[5])
    cv.pset(24, 4, ST[4])
    cv.pset(19, 7, ST[4])
    cv.pset(19, 8, ST[3])
    cv.pset(28, 7, ST[4])
    cv.pset(28, 8, ST[3])

    # 6. Two carved pink lotus petals opening sideways (3/4 cupped inner bowl + carved exterior wall)
    for side in (-1, 1):
        petal_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
        for lx in range(1, 17):
            x = lx if side == -1 else (47 - lx)
            t = max(0.0, min(1.0, (15.5 - lx) / 14.5))

            y_up = 7.4 * (1.0 - t) + 5.3 * t - 4.3 * math.sin(math.pi * t)
            y_lip = 14.5 * ((1.0 - t) ** 1.12) + 5.6 * (1.0 - (1.0 - t) ** 1.12) + 1.4 * math.sin(math.pi * t)
            y_bot = 18.8 * ((1.0 - t) ** 0.85) + 6.4 * (1.0 - (1.0 - t) ** 0.85) + 3.0 * math.sin(math.pi * (t ** 0.9))

            yi_min = round(y_up)
            yi_lip = round(y_lip)
            yi_max = max(yi_min + 1, round(y_bot))

            # Gentle curved inner hinge edge framing the dark-green playing space
            if lx == 16 and not (9 <= (yi_min + yi_max) // 2 <= 17):
                continue
            for y in range(yi_min, yi_max + 1):
                if lx == 16 and (y < 9 or y > 17):
                    continue

                if y <= yi_lip:
                    # 3/4 Top-facing concave lotus bowl & sculpted rims
                    denom = max(1.0, float(yi_lip - yi_min))
                    s = (y - yi_min) / denom
                    is_vein = (0.2 < t < 0.88) and (abs(s - 0.36) < 0.09 or abs(s - 0.68) < 0.09)

                    if y == yi_min + 1:
                        # Top carved petal rim bevel
                        if side == -1:
                            col = KI[5] if 0.25 < t < 0.65 else PK[5]
                        else:
                            col = PK[5] if t < 0.55 else PK[4]
                    elif y == yi_lip:
                        # Front lip bevel separating top concave plane from front outer belly
                        col = PK[5] if side == -1 else (PK[4] if t < 0.6 else PK[3])
                    elif is_vein:
                        col = PK[4] if side == -1 else PK[3]
                    else:
                        if side == -1:
                            # Left petal bowl faces slightly top-right (shaded inner hinge, bright outer scoop)
                            if t > 0.55:
                                col = PK[4]
                            elif t > 0.22:
                                col = PK[3] if s > 0.45 else PK[4]
                            else:
                                col = PK[2]
                        else:
                            # Right petal inner bowl faces directly toward top-left light
                            if t > 0.65:
                                col = PK[4]
                            elif s < 0.55:
                                col = PK[5]
                            else:
                                col = PK[4]
                else:
                    # Carved exterior front-lower petal wall (depth & fluted ribs)
                    denom2 = max(1.0, float(yi_max - yi_lip))
                    s2 = (y - yi_lip) / denom2
                    is_rib = (0.15 < t < 0.82) and abs(s2 - 0.48) < 0.12

                    if side == -1:
                        # Left petal outer belly catches top-left light on upper curve
                        if is_rib:
                            col = PK[4] if t > 0.35 else PK[3]
                        elif s2 < 0.38:
                            col = PK[4] if t > 0.4 else PK[3]
                        elif s2 < 0.72:
                            col = PK[3] if t > 0.45 else PK[2]
                        else:
                            col = PK[1]
                    else:
                        # Right petal outer belly faces bottom-right away from top-left light
                        if is_rib:
                            col = PK[3] if t < 0.4 else PK[2]
                        elif s2 < 0.4:
                            col = PK[2]
                        else:
                            col = PK[1]

                petal_map[(x, y)] = col

        cv.commit_region(petal_map, PK[0])

        # Small carved green lotus sepal clasp anchoring each petal base to the oval stand
        sepal_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
        for lx in range(9, 16):
            x = lx if side == -1 else (47 - lx)
            st = (lx - 9) / 6.0
            yt = round(17.5 - 1.3 * math.sin(math.pi * st))
            yb = round(19.8 + 0.5 * st)
            for y in range(yt, yb + 1):
                if side == -1:
                    col = MI[5] if y == yt + 1 else (MI[3] if st < 0.6 else MI[2])
                else:
                    col = MI[3] if y == yt + 1 else (MI[2] if st < 0.5 else MI[1])
                sepal_map[(x, y)] = col
        cv.commit_region(sepal_map, MI[0])

    return cv.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elf-willow-moon-guitar", (32, 48), build_willow_moon_guitar()),
        ("fa-elf-acorn-bath-stool", (32, 32), build_acorn_bath_stool()),
        ("fa-elf-folded-petal-swing-cradle", (48, 32), build_folded_petal_swing_cradle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()