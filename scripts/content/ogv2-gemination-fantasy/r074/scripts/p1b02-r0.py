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


RAMP_RGBA: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for cols in RAMP_RGBA.values() for rgba in cols
}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def put_row(img: Image.Image, x0: int, y: int, colors: list[tuple[int, int, int, int]]) -> None:
    for i, col in enumerate(colors):
        put_px(img, x0 + i, y, col)


def fill_span(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def draw_clay_sandal_planter() -> Image.Image:
    """32x16: Long ochre slipper resting flat with curled pointed toe and 3 thick succulent leaves in wide heel."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    Y = RAMP_RGBA["yellow"]   # [0..5] ochre clay
    G = RAMP_RGBA["green"]    # [0..5] succulent leaves
    S = RAMP_RGBA["soil"]     # [0..5] potting soil
    A = RAMP_RGBA["asphalt"]  # [0..5] contact shadow

    # 1. Soft opaque contact shadow under flat sole and rising curled toe
    fill_span(img, 3, 25, 14, A[1])
    fill_span(img, 5, 22, 14, A[0])
    fill_span(img, 24, 27, 13, A[1])
    put_px(img, 2, 13, A[1])

    # 2. Main ochre slipper hull (heel bowl x=1..15, enclosed vamp x=16..25)
    # Back heel rim & upper vamp outline
    draw.rectangle([3, 5, 23, 12], fill=Y[2])
    fill_span(img, 3, 22, 13, Y[0])  # flat sole bottom outline

    # Left heel outer curve outline
    put_px(img, 3, 5, Y[0])
    put_px(img, 2, 6, Y[0])
    for y in range(7, 12):
        put_px(img, 1, y, Y[0])
    put_px(img, 2, 12, Y[0])

    # Back rim of heel opening & potting soil cavity (x=3..14, y=6..8)
    fill_span(img, 4, 15, 5, Y[0])
    for y in range(6, 9):
        for x in range(3, 15):
            shade = S[1] if (x + y) % 3 == 0 else (S[2] if x < 9 else S[0])
            put_px(img, x, y, shade)
    put_px(img, 5, 7, S[3])
    put_px(img, 12, 7, S[2])

    # Lit left rim curve of heel bowl
    put_px(img, 2, 7, Y[5])
    put_px(img, 2, 8, Y[4])
    put_px(img, 2, 9, Y[4])
    put_px(img, 3, 6, Y[4])
    put_px(img, 3, 9, Y[5])

    # Front rim lip of wide heel opening (y=9, x=3..15)
    for x in range(3, 16):
        c = Y[5] if x in (4, 5) else (Y[4] if x <= 11 else Y[3])
        put_px(img, x, 9, c)

    # Raised clay vamp collar separating open heel from roofed slipper vamp (x=15..16, y=5..9)
    put_px(img, 14, 6, S[0])
    put_px(img, 14, 7, S[0])
    put_px(img, 14, 8, S[0])
    put_px(img, 15, 6, Y[4])
    put_px(img, 15, 7, Y[5])
    put_px(img, 15, 8, Y[4])
    put_px(img, 16, 5, Y[0])
    put_px(img, 16, 6, Y[5])
    put_px(img, 16, 7, Y[4])
    put_px(img, 16, 8, Y[3])

    # Vamp top plane (3/4 top deck y=5..8, x=17..24)
    fill_span(img, 17, 23, 5, Y[0])
    put_row(img, 17, 6, [Y[4], Y[5], Y[4], Y[4], Y[4], Y[3], Y[3]])
    put_row(img, 17, 7, [Y[4], Y[4], Y[4], Y[3], Y[3], Y[3], Y[3]])
    put_row(img, 17, 8, [Y[3], Y[3], Y[3], Y[3], Y[2], Y[2], Y[2]])

    # Slipper front side wall & sole welt detail (y=10..12, x=2..24)
    for x in range(2, 24):
        put_px(img, x, 10, Y[3] if x <= 10 else Y[2])
        # Subtle incised terracotta sole weltstitch at y=11
        if 3 <= x <= 22 and x % 2 == 1:
            put_px(img, x, 11, Y[1])
        else:
            put_px(img, x, 11, Y[2] if x <= 15 else Y[1])
        if x >= 3:
            put_px(img, x, 12, Y[1])

    # 3. Upward-curled pointed toe on right (x=23..30, y=1..12), hooking back at top
    put_row(img, 26, 1, [Y[0], Y[0], Y[0]])
    put_row(img, 25, 2, [Y[0], Y[5], Y[4], Y[3], Y[0]])
    put_row(img, 25, 3, [Y[0], Y[0], Y[4], Y[3], Y[2], Y[0]])
    put_row(img, 27, 4, [Y[0], Y[4], Y[3], Y[0]])
    put_row(img, 26, 5, [Y[0], Y[4], Y[3], Y[2], Y[0]])
    put_row(img, 24, 6, [Y[0], Y[0], Y[4], Y[3], Y[2], Y[1], Y[0]])
    put_row(img, 24, 7, [Y[4], Y[4], Y[3], Y[3], Y[2], Y[1], Y[0]])
    put_row(img, 24, 8, [Y[3], Y[3], Y[2], Y[2], Y[1], Y[0]])
    put_row(img, 24, 9, [Y[2], Y[2], Y[1], Y[1], Y[0]])
    put_row(img, 24, 10, [Y[1], Y[1], Y[1], Y[0]])
    put_row(img, 24, 11, [Y[1], Y[1], Y[0]])
    put_row(img, 23, 12, [Y[1], Y[0]])

    # Subtle decorative ochre ridge on vamp top
    put_px(img, 19, 7, Y[4])
    put_px(img, 20, 7, Y[4])
    put_px(img, 21, 8, Y[3])

    # 4. Three thick green succulent leaves filling the wide heel opening
    # Leaf 1: thick left succulent pad leaning up-left (x=1..7, y=1..8)
    put_row(img, 3, 1, [G[0], G[0], G[0]])
    put_row(img, 2, 2, [G[0], G[5], G[4], G[3], G[0]])
    put_row(img, 1, 3, [G[0], G[4], G[5], G[4], G[3], G[0]])
    put_row(img, 1, 4, [G[0], G[4], G[4], G[3], G[3], G[2], G[0]])
    put_row(img, 2, 5, [G[0], G[3], G[4], G[3], G[2], G[0]])
    put_row(img, 3, 6, [G[0], G[2], G[3], G[2], G[0]])
    put_row(img, 4, 7, [G[0], G[2], G[1], G[0]])

    # Leaf 3: thick right succulent pad leaning up-right (x=10..16, y=1..8)
    put_row(img, 12, 1, [G[0], G[0], G[0]])
    put_row(img, 11, 2, [G[0], G[4], G[5], G[3], G[0]])
    put_row(img, 11, 3, [G[0], G[4], G[4], G[3], G[2], G[0]])
    put_row(img, 10, 4, [G[0], G[4], G[4], G[3], G[2], G[1], G[0]])
    put_row(img, 10, 5, [G[0], G[3], G[3], G[2], G[1], G[0]])
    put_row(img, 10, 6, [G[0], G[3], G[2], G[1], G[0]])
    put_row(img, 10, 7, [G[0], G[2], G[1], G[0]])

    # Leaf 2: plump center foreground succulent pad overlapping inner edges (x=6..12, y=0..8)
    put_row(img, 8, 0, [G[0], G[0], G[0]])
    put_row(img, 7, 1, [G[0], G[5], G[4], G[3], G[0]])
    put_row(img, 6, 2, [G[0], G[4], G[5], G[4], G[3], G[2], G[0]])
    put_row(img, 6, 3, [G[0], G[4], G[4], G[4], G[3], G[2], G[0]])
    put_row(img, 6, 4, [G[0], G[4], G[4], G[3], G[3], G[1], G[0]])
    put_row(img, 6, 5, [G[0], G[3], G[4], G[3], G[2], G[1], G[0]])
    put_row(img, 7, 6, [G[0], G[3], G[3], G[2], G[0]])
    put_row(img, 7, 7, [G[0], G[2], G[2], G[1], G[0]])
    put_row(img, 8, 8, [G[0], G[1], G[0]])

    return img


def _render_bread_peel(
    img: Image.Image,
    owner_grid: list[list[tuple[str, int] | None]],
    cx: float,
    cy: float,
    angle_deg: float,
    rx: float,
    shaft_len: float,
    ramp_name: str,
) -> set[tuple[int, int]]:
    """Draws one broad rounded wooden bread paddle (peel) with 3/4 board bevel and cast overlap shadow."""
    ramp = RAMP_RGBA[ramp_name]
    n_shades = len(ramp)
    theta = math.radians(angle_deg)
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)

    mask: set[tuple[int, int]] = set()
    uv_map: dict[tuple[int, int], tuple[float, float, float]] = {}

    for py in range(img.height):
        for px in range(img.width):
            dx = px - cx
            dy = py - cy
            u = dx * cos_t + dy * sin_t
            v = -dx * sin_t + dy * cos_t

            if v < -7.6 or v > shaft_len:
                continue

            if v <= 1.5:
                t_top = max(0.0, (-v + 0.5) / 8.1)
                if t_top >= 1.0:
                    continue
                hw = rx * ((1.0 - (t_top ** 2.15)) ** 0.48)
            elif v <= 6.5:
                t_sh = (v - 1.5) / 5.0
                hw = 1.85 + (rx - 1.85) * 0.5 * (1.0 + math.cos(math.pi * t_sh))
            else:
                hw = 1.85

            if abs(u) <= hw:
                mask.add((px, py))
                uv_map[(px, py)] = (u, v, hw)

    # Cast drop shadow onto previously drawn paddles to the bottom-right (1-2px)
    for (px, py) in mask:
        for sx, sy in ((px + 1, py), (px + 2, py + 1), (px + 1, py + 1)):
            if 0 <= sx < img.width and 0 <= sy < img.height and (sx, sy) not in mask:
                prev = owner_grid[sy][sx]
                if prev is not None:
                    prev_ramp_name, prev_idx = prev
                    if prev_idx > 0:
                        new_idx = max(1, prev_idx - 2)
                        put_px(img, sx, sy, RAMP_RGBA[prev_ramp_name][new_idx])
                        owner_grid[sy][sx] = (prev_ramp_name, new_idx)

    # Identify outline pixels (4-connected boundary inside mask)
    outline: set[tuple[int, int]] = set()
    for (px, py) in mask:
        if (
            (px - 1, py) not in mask
            or (px + 1, py) not in mask
            or (px, py - 1) not in mask
            or (px, py + 1) not in mask
        ):
            outline.add((px, py))

    # Shade interior & outline
    for (px, py) in mask:
        if (px, py) in outline:
            idx = 0
        else:
            u, v, hw = uv_map[(px, py)]
            norm_u = u / max(1.0, hw)  # -1 (left) .. +1 (right)
            # Base directional lighting from top-left
            light = 0.62 - 0.24 * norm_u - 0.018 * v

            # 3/4 wooden board thickness bevel along top & left rim
            top_bevel = (px, py - 1) in outline or (px - 1, py) in outline
            right_edge = (px + 1, py) in outline or (px, py + 1) in outline

            if top_bevel and not right_edge:
                light += 0.24
            elif right_edge and not top_bevel:
                light -= 0.20

            # Subtle baker's peel scooped tip bevel & longitudinal wood grain
            if -6.6 < v < -4.6 and abs(norm_u) < 0.7:
                light += 0.08
            grain_wave = math.sin(u * 2.3 + 0.35 * math.sin(v * 0.7))
            if grain_wave > 0.75:
                light -= 0.09
            elif grain_wave < -0.80:
                light += 0.07

            # Carve subtle palm-frond chevron mark at blade center-throat
            if -1.5 <= v <= 1.5 and abs(abs(u) - (v + 1.8) * 0.75) < 0.42 and abs(u) < 2.8:
                light -= 0.16

            idx = int(round(light * (n_shades - 1)))
            idx = max(1, min(n_shades - 1, idx))

        put_px(img, px, py, ramp[idx])
        owner_grid[py][px] = (ramp_name, idx)

    return mask


def draw_palm_frond_bread_peel_rack() -> Image.Image:
    """32x48: Three broad wooden bread paddles standing blade-up in a turquoise floor crock, fanned above rim."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    T = RAMP_RGBA["teal"]     # [0..5] glazed turquoise floor crock
    A = RAMP_RGBA["asphalt"]  # [0..5] contact shadow

    # 1. Soft opaque ground contact shadow under crock base (y=44..46)
    for py in range(43, 47):
        for px in range(5, 27):
            dx = (px - 16.0) / 9.8
            dy = (py - 44.8) / 1.9
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put_px(img, px, py, A[0] if d2 < 0.58 else A[1])

    # Helper for crock outer half-width by y (y=27..45)
    def crock_hw(py: int) -> float:
        if py <= 29:
            return 9.5
        if py == 30:
            return 8.5
        if py == 31:
            return 8.7
        if py <= 38:
            # Gently swelling ceramic belly
            t = (py - 31) / 7.0
            return 8.7 + 0.65 * math.sin(math.pi * t)
        if py <= 44:
            # Taper to sturdy pottery foot
            t = (py - 38) / 6.0
            return 8.85 - 2.35 * (t ** 1.35)
        return 4.8  # py == 45 bottom arc

    # 2. Turquoise crock main cylindrical body (y=28..45)
    crock_mask: set[tuple[int, int]] = set()
    for py in range(28, 46):
        hw = crock_hw(py)
        for px in range(32):
            if abs(px - 15.5) <= hw:
                crock_mask.add((px, py))

    # Add full top rim ellipse (cx=15.5, cy=27.0, rx=9.5, ry=3.2) to crock_mask
    rim_mask: set[tuple[int, int]] = set()
    cavity_mask: set[tuple[int, int]] = set()
    for py in range(23, 32):
        for px in range(32):
            dx_r = (px - 15.5) / 9.6
            dy_r = (py - 27.0) / 3.25
            if dx_r * dx_r + dy_r * dy_r <= 1.0:
                rim_mask.add((px, py))
                crock_mask.add((px, py))
            dx_c = (px - 15.5) / 7.1
            dy_c = (py - 27.0) / 2.05
            if dx_c * dx_c + dy_c * dy_c <= 1.0:
                cavity_mask.add((px, py))

    # Paint crock body first
    for (px, py) in crock_mask:
        is_outer = (
            (px - 1, py) not in crock_mask
            or (px + 1, py) not in crock_mask
            or (px, py - 1) not in crock_mask
            or (px, py + 1) not in crock_mask
        )
        if is_outer:
            put_px(img, px, py, T[0])
            continue

        hw = max(1.0, crock_hw(py))
        nx = (px - 15.5) / hw  # -1..+1 across cylinder
        curve_y = py - 1.55 * math.sqrt(max(0.0, 1.0 - nx * nx))

        # Cylindrical 3/4 shading with glazed specular band on left-front
        if nx < -0.78:
            base_idx = 2
        elif nx < -0.45:
            base_idx = 4
        elif nx < -0.18:
            base_idx = 5 if (32.0 <= curve_y <= 39.5) else 4
        elif nx < 0.25:
            base_idx = 3
        elif nx < 0.65:
            base_idx = 2
        else:
            base_idx = 1

        # Under-rim neck tuck shadow
        if 29.2 <= curve_y <= 30.6:
            base_idx = max(1, base_idx - 2)
        # Upper & lower glazed ceramic rings
        elif 31.3 <= curve_y <= 32.1 or 40.5 <= curve_y <= 41.3:
            base_idx = min(5, base_idx + 1) if nx < 0.4 else base_idx
        # Embossed palm-frond relief motif around crock belly (curve_y 33.5..39.0)
        elif 33.6 <= curve_y <= 39.0:
            # Repeating palm-frond herringbones around belly
            cell_x = ((px - 7) % 6) - 2.5
            vy = curve_y - 34.0
            if abs(cell_x) < 0.6 and 0.5 <= vy <= 4.5:
                base_idx = min(5, base_idx + 1)
            elif abs(abs(cell_x) - ((vy % 2.2) * 0.9 + 0.5)) < 0.55 and abs(cell_x) <= 2.4:
                base_idx = min(5, base_idx + 1) if nx < 0.35 else max(1, base_idx - 1)

        if py >= 43:
            base_idx = max(1, base_idx - 1)

        put_px(img, px, py, T[base_idx])

    # Paint crock rolled top rim & dark hollow interior (before paddles so back rim stays behind shafts)
    def paint_rim_pixel(px: int, py: int) -> None:
        is_rim_outer = (
            (px - 1, py) not in rim_mask
            or (px + 1, py) not in rim_mask
            or (px, py - 1) not in rim_mask
            or (px, py + 1) not in rim_mask
        )
        if is_rim_outer and py <= 27:
            put_px(img, px, py, T[0])
            return
        if is_rim_outer and (px <= 7 or px >= 24):
            put_px(img, px, py, T[0])
            return
        # Rim adjacent to inner cavity gets crisp dark inner outline
        if any((px + ox, py + oy) in cavity_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            if py <= 27:
                put_px(img, px, py, T[0])
                return
        nx = (px - 15.5) / 9.5
        if nx < -0.25:
            idx = 5 if py in (25, 28, 29) else 4
        elif nx < 0.30:
            idx = 4 if py >= 28 else 3
        elif nx < 0.70:
            idx = 3 if py >= 28 else 2
        else:
            idx = 2
        if py == 30 and not is_rim_outer:
            idx = max(2, idx - 1)
        put_px(img, px, py, T[idx])

    for (px, py) in rim_mask:
        if (px, py) in cavity_mask:
            # Dark crock interior (slight teal bounce on far right inner wall)
            put_px(img, px, py, T[1] if (px >= 19 and py in (26, 27)) else T[0])
        else:
            paint_rim_pixel(px, py)

    # 3. Three broad wooden bread paddles standing blade-up, overlapping like a fan above the rim
    owner_grid: list[list[tuple[str, int] | None]] = [[None] * 32 for _ in range(48)]

    # Back-right paddle (tilted right, warm oak wood)
    _render_bread_peel(
        img, owner_grid, cx=23.0, cy=12.0, angle_deg=21.0, rx=6.1, shaft_len=16.5, ramp_name="wood"
    )
    # Center paddle (tall upright, overlapping right paddle, warm chestnut cha)
    _render_bread_peel(
        img, owner_grid, cx=15.5, cy=9.5, angle_deg=0.5, rx=6.3, shaft_len=18.5, ramp_name="cha"
    )
    # Front-left paddle (tilted left, overlapping center paddle, sunlit golden cedar)
    _render_bread_peel(
        img, owner_grid, cx=8.0, cy=12.0, angle_deg=-21.0, rx=6.1, shaft_len=16.5, ramp_name="cedar"
    )

    # 4. Re-draw ONLY the front lip of the turquoise crock rim (py >= 28) over the paddle shafts
    for (px, py) in rim_mask:
        if py >= 28 and (px, py) not in cavity_mask:
            paint_rim_pixel(px, py)
    # Crisp dark inner lip seam right at y=28 where shafts tuck behind front ceramic rim
    for px in range(9, 23):
        if (px, 28) in cavity_mask and (px, 29) in rim_mask:
            if owner_grid[28][px] is not None:
                # Shade base of wooden shaft slightly as it enters the dark crock mouth
                r_name, r_idx = owner_grid[28][px]
                if r_idx > 0:
                    put_px(img, px, 28, RAMP_RGBA[r_name][max(1, r_idx - 2)])
            put_px(img, px, 29, T[4] if px < 15 else (T[3] if px < 19 else T[2]))

    # Re-enforce crisp outer crock outline at y=28..30 sides
    for py in range(27, 32):
        for px in (6, 25):
            if (px, py) in crock_mask:
                put_px(img, px, py, T[0])

    return img


def draw_caravan_lentil_bins() -> Image.Image:
    """32x16: Two crescent-shaped clay bins fit back to back, heaped with orange and pale green lentils."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    rng = random.Random(20261212)

    S = RAMP_RGBA["soil"]     # [0..5] earthen caravan clay bins
    OR = RAMP_RGBA["orange"]  # [0..5] heaped orange lentils
    GR = RAMP_RGBA["moss"]    # [0..5] heaped pale green lentils
    A = RAMP_RGBA["asphalt"]  # [0..5] contact shadow

    # Left crescent top-plane spans by y: convex back on right (x->15), concave notch on outer left (x=1->4->1)
    left_spans: dict[int, tuple[int, int]] = {
        1: (3, 8),
        2: (1, 11),
        3: (1, 13),
        4: (3, 15),
        5: (4, 15),
        6: (3, 15),
        7: (1, 13),
        8: (1, 11),
        9: (3, 8),
    }

    L_rim: set[tuple[int, int]] = set()
    R_rim: set[tuple[int, int]] = set()
    for py, (x0, x1) in left_spans.items():
        for px in range(x0, x1 + 1):
            L_rim.add((px, py))
            R_rim.add((31 - px, py))

    # Extrude 5px vertical 3/4 clay front wall downward from both crescent rims
    WALL_H = 5
    L_wall: set[tuple[int, int]] = set()
    R_wall: set[tuple[int, int]] = set()
    for (px, py) in L_rim:
        for dy in range(1, WALL_H + 1):
            if py + dy < 16 and (px, py + dy) not in L_rim:
                L_wall.add((px, py + dy))
    for (px, py) in R_rim:
        for dy in range(1, WALL_H + 1):
            if py + dy < 16 and (px, py + dy) not in R_rim:
                R_wall.add((px, py + dy))

    all_clay = L_rim | R_rim | L_wall | R_wall

    # 1. Ground contact shadow directly beneath front walls (y=11..15)
    for (px, py) in L_wall | R_wall:
        if (px, py + 1) not in all_clay and py + 1 < 16:
            put_px(img, px, py + 1, A[0])
            if px + 1 < 32 and (px + 1, py + 1) not in all_clay:
                put_px(img, px + 1, py + 1, A[1])
    for px in (2, 10, 11, 20, 21, 29):
        if img.getpixel((px, 14))[3] == 0:
            put_px(img, px, 14, A[1])

    # 2. Paint 3/4 clay front walls for Left and Right crescent bins
    def paint_bin_wall(wall_set: set[tuple[int, int]], rim_set: set[tuple[int, int]], is_left: bool) -> None:
        for (px, py) in sorted(wall_set, key=lambda p: p[1]):
            # Check if this wall pixel belongs to the upper horn peeking inside the concave notch
            in_notch = (px <= 3 or px >= 28) and py <= 6
            # Distance below lowest rim pixel directly above (in same segment)
            ry = py - 1
            while ry >= 0 and (px, ry) not in rim_set:
                ry -= 1
            dy = py - ry

            # Boundary checks (separate L and R bins cleanly along x=15 / x=16 seam!)
            own_bin = rim_set | wall_set
            is_bottom = (px, py + 1) not in own_bin
            is_side = (px - 1, py) not in own_bin or (px + 1, py) not in own_bin
            # Separate upper-horn wall inside notch from lower-horn rim below it
            touches_lower_horn = in_notch and (px, py + 1) in rim_set

            if is_bottom or is_side or touches_lower_horn:
                put_px(img, px, py, S[0])
                continue

            if in_notch:
                put_px(img, px, py, S[1] if dy == 1 else S[2])
                continue

            # Global top-left lighting across curved crescent walls
            if is_left:
                base = 4 if px <= 5 else (3 if px <= 10 else 2)
            else:
                base = 3 if px <= 21 else (2 if px <= 26 else 1)

            if dy == 1:
                idx = max(1, base - 1)  # under-rim lip shadow
            elif dy == 2:
                # Caravan incised relief cord band
                idx = min(5, base + 1) if (px + py) % 2 == 0 else base
            elif dy == 3:
                idx = base
            else:
                idx = max(1, base - 1)

            put_px(img, px, py, S[idx])

    paint_bin_wall(L_wall, L_rim, is_left=True)
    paint_bin_wall(R_wall, R_rim, is_left=False)

    # 3. Paint top clay rims of both crescents (with crisp dark outer/seam outline & lit clay lip)
    def paint_bin_rim(rim_set: set[tuple[int, int]], wall_set: set[tuple[int, int]]) -> set[tuple[int, int]]:
        own_bin = rim_set | wall_set
        interior: set[tuple[int, int]] = set()
        for (px, py) in rim_set:
            on_rim_edge = (
                (px - 1, py) not in rim_set
                or (px + 1, py) not in rim_set
                or (px, py - 1) not in rim_set
                or (px, py + 1) not in rim_set
            )
            if not on_rim_edge:
                interior.add((px, py))
                continue

            # Outer silhouette & back-to-back central seam (x=15 / x=16) get darkest clay outline S[0],
            # while the front-bottom edge bordering its own front clay wall gets the lit rounded rim lip!
            silhouette_top_or_seam = (
                (px, py - 1) not in own_bin
                or (px - 1, py) not in own_bin
                or (px + 1, py) not in own_bin
            )
            front_lip_over_wall = (px, py + 1) in wall_set and not (px in (15, 16))

            if silhouette_top_or_seam and not front_lip_over_wall:
                put_px(img, px, py, S[0])
            else:
                # Lit clay front lip (top-left brighter, right darker)
                if px <= 8:
                    put_px(img, px, py, S[5] if px <= 5 else S[4])
                elif px <= 14:
                    put_px(img, px, py, S[3])
                elif px <= 23:
                    put_px(img, px, py, S[4] if px <= 20 else S[3])
                else:
                    put_px(img, px, py, S[3] if px <= 27 else S[2])
        return interior

    L_int = paint_bin_rim(L_rim, L_wall)
    R_int = paint_bin_rim(R_rim, R_wall)

    # Keep a 1px visible inner clay rim ledge around the border, then heap lentils above the inner core!
    def paint_lentil_heap(
        interior: set[tuple[int, int]],
        lentil_ramp: list[tuple[int, int, int, int]],
        peak_cx: float,
        peak_cy: float,
    ) -> None:
        # First lay inner clay rim bevel on outer ring of interior
        core: set[tuple[int, int]] = set()
        for (px, py) in interior:
            innermost = (
                (px - 1, py) in interior
                and (px + 1, py) in interior
                and (px, py - 1) in interior
                and (px, py + 1) in interior
            )
            if innermost or py in (2, 3, 7, 8) and ((px - 1, py) in interior and (px + 1, py) in interior):
                core.add((px, py))
            else:
                # Inner clay rim bevel (lit on right/bottom inner wall facing top-left light, shaded on top/left)
                if px < peak_cx or py < peak_cy:
                    put_px(img, px, py, S[2])
                else:
                    put_px(img, px, py, S[4])

        # Expand heap upward by 1px near the center peak so the lentils visibly mound high!
        heap: set[tuple[int, int]] = set(core)
        for (px, py) in list(core):
            if abs(px - peak_cx) <= 3.6 and py >= 3 and (px, py - 1) in interior:
                heap.add((px, py - 1))

        for (px, py) in sorted(heap):
            # Normalized offset relative to mound peak (top-left of mound is brightly sunlit!)
            dx = (px - (peak_cx - 1.2)) / 5.2
            dy = (py - (peak_cy - 1.0)) / 3.2
            dist = math.sqrt(dx * dx + dy * dy)

            # Granular individual lentil stipple texture
            grain = ((px * 7 + py * 13 + rng.randint(0, 1)) % 3) - 1  # -1, 0, +1
            if dist < 0.48:
                idx = 5 if (px + py) % 2 == 0 else 4
            elif dist < 0.85:
                idx = 4 + (1 if grain > 0 and dy < 0.2 else (0 if grain >= 0 else -1))
            elif dist < 1.25:
                idx = 3 + (1 if grain > 0 and dx < 0.3 else (-1 if grain < 0 else 0))
            else:
                idx = 2 if (px + py) % 2 == 0 else 1

            # Tuck bottom/right rim contact into dark grain crevice
            if (px, py + 1) not in heap and py >= 7:
                idx = min(idx, 2)
            if (px + 1, py) not in heap and px > peak_cx + 2:
                idx = min(idx, 2)

            idx = max(1, min(5, idx))
            put_px(img, px, py, lentil_ramp[idx])

    # Left crescent heaped with bright orange lentils; right crescent heaped with pale green lentils
    paint_lentil_heap(L_int, OR, peak_cx=8.8, peak_cy=5.0)
    paint_lentil_heap(R_int, GR, peak_cx=22.2, peak_cy=5.0)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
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
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-clay-sandal-planter", (32, 16), draw_clay_sandal_planter()),
        ("fa-palm-frond-bread-peel-rack", (32, 48), draw_palm_frond_bread_peel_rack()),
        ("fa-caravan-lentil-bins", (32, 16), draw_caravan_lentil_bins()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()