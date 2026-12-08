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
VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put_px(px, w: int, h: int, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def draw_oval_shadow(px, w: int, h: int, cx: float, cy: float, rx: float, ry: float,
                     inner_col: tuple[int, int, int, int],
                     outer_col: tuple[int, int, int, int]) -> None:
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.65:
                px[x, y] = inner_col
            elif d <= 1.0:
                px[x, y] = outer_col


def render_palm_frond(
    px,
    w: int,
    h: int,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    hang_depth: float,
    up_thick: float,
    leaflets: float,
    shade_bias: int = 0,
    max_y_near_crown: tuple[int, int, int] | None = None,
) -> None:
    """Draw a broad 3/4 palm frond with scalloped leaflets, midrib highlight, and foliage[0] outline."""
    fol = PAL["foliage"]
    grid_shade: list[list[int]] = [[-1] * w for _ in range(h)]

    steps = 96
    dir_x = 1.0 if p2[0] >= p0[0] else -1.0

    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]

        env = math.sin(math.pi * (t ** 0.72))
        stem_pad = 0.45 * (1.0 - t)
        up_h = max(1.05, up_thick * (env + stem_pad * 0.6))

        if t < 0.12:
            scallop = 0.65
            rib_groove = False
        else:
            phase = ((t - 0.12) / 0.88) * leaflets
            frac = phase - math.floor(phase)
            scallop = 0.56 + 0.44 * math.sin(math.pi * frac)
            rib_groove = frac > 0.82

        down_h = max(1.15, hang_depth * env * scallop + 0.8 * stem_pad)

        iy_min = int(math.floor(by - up_h))
        iy_max = int(math.ceil(by + down_h))
        for iy in range(iy_min, iy_max + 1):
            dy = iy - by
            if dy < -up_h or dy > down_h:
                continue
            slant = dir_x * max(0.0, dy) * 0.28
            for dx_off in (-0.55, 0.0, 0.55):
                ix = int(round(bx + slant + dx_off))
                if not (0 <= ix < w and 0 <= iy < h):
                    continue
                if max_y_near_crown is not None:
                    cx_min, cx_max, y_cap = max_y_near_crown
                    if cx_min <= ix <= cx_max and iy > y_cap:
                        continue

                # Determine shade from top-left lighting & blade plane
                light_x = -0.5 if ix > 24 else (0.5 if ix < 18 else 0.0)
                if abs(dy) <= 0.75:
                    s = 5 + (1 if (t < 0.65 and light_x >= 0) else 0)
                elif dy < 0:
                    s = 4 + (1 if light_x >= 0 and t < 0.75 else 0)
                else:
                    frac_down = dy / max(1.0, down_h)
                    if rib_groove and frac_down > 0.25:
                        s = 1
                    elif frac_down < 0.45:
                        s = 3 + (1 if light_x > 0 else 0)
                    else:
                        s = 2
                s = max(1, min(6, s + shade_bias))
                if s > grid_shade[iy][ix]:
                    grid_shade[iy][ix] = s

    # Apply 1px foliage[0] outline around the frond mask and fill interior
    for y in range(h):
        for x in range(w):
            s = grid_shade[y][x]
            if s < 0:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or grid_shade[ny][nx] < 0:
                    is_edge = True
                    break
            px[x, y] = fol[0] if is_edge else fol[s]


def draw_coconut(px, w: int, h: int, cx: float, cy: float, r: float) -> None:
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    inside: list[list[bool]] = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if math.hypot(x - cx, y - cy) <= r:
                inside[y][x] = True

    for y in range(h):
        for x in range(w):
            if not inside[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or not inside[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                px[x, y] = dw[0]
            else:
                nx_v = (x - cx) / r
                ny_v = (y - cy) / r
                lit = -(nx_v * 0.7 + ny_v * 0.7)
                if lit > 0.42:
                    px[x, y] = wd[6]
                elif lit > 0.12:
                    px[x, y] = wd[5]
                elif lit > -0.22:
                    px[x, y] = wd[4]
                elif lit > -0.52:
                    px[x, y] = wd[3]
                else:
                    px[x, y] = wd[2]


def make_coconut_palm() -> Image.Image:
    w, h = 48, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadow under root base
    draw_oval_shadow(px, w, h, 26.0, 44.0, 9.5, 2.6, PAL["ink"][0], PAL["soil"][0])

    # 2. Short leaning trunk with pale curved bands across exposed bark
    wd = PAL["wood"]
    cd = PAL["cedar"]
    cr = PAL["cream"]

    trunk_mask: list[list[bool]] = [[False] * w for _ in range(h)]
    trunk_cx: dict[int, float] = {}
    trunk_hw: dict[int, float] = {}

    for y in range(18, 45):
        t = (44 - y) / 26.0  # 0 at base y=44, 1 at crown y=18
        cx = 27.0 - 6.0 * math.sin(t * 1.18)
        flare = 1.9 * ((1.0 - min(1.0, t / 0.22)) ** 2) if t < 0.22 else 0.0
        hw = 2.9 + 1.1 * (1.0 - t) + flare
        trunk_cx[y] = cx
        trunk_hw[y] = hw
        for x in range(w):
            if abs(x - cx) <= hw:
                trunk_mask[y][x] = True

    for y in range(18, 45):
        cx = trunk_cx[y]
        hw = trunk_hw[y]
        for x in range(w):
            if not trunk_mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or not trunk_mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                px[x, y] = wd[0]
                continue

            rel_x = (x - cx) / max(1.0, hw)
            # Curved horizontal bands every 4 px along trunk
            curve_y = y - int(round(0.45 * (1.0 - rel_x * rel_x) * 2.0))
            is_pale_band = (curve_y % 4 == 0) and (24 <= y <= 42)

            if y < 24:
                # Deep crown cast shadow on upper trunk
                px[x, y] = wd[1] if rel_x > 0.1 else wd[2]
            elif is_pale_band:
                if rel_x < -0.35:
                    px[x, y] = cr[5]
                elif rel_x < 0.15:
                    px[x, y] = cr[4]
                elif rel_x < 0.55:
                    px[x, y] = cr[2]
                else:
                    px[x, y] = cd[2]
            else:
                if rel_x < -0.35:
                    px[x, y] = cd[4]
                elif rel_x < 0.15:
                    px[x, y] = cd[3]
                elif rel_x < 0.55:
                    px[x, y] = cd[2]
                else:
                    px[x, y] = cd[1]

    # 3. Back & lower sweeping fronds (behind coconuts)
    render_palm_frond(px, w, h, (20.0, 15.0), (11.0, 4.0), (3.0, 10.0),
                      hang_depth=4.8, up_thick=2.0, leaflets=5.0, shade_bias=-1)
    render_palm_frond(px, w, h, (22.0, 15.0), (33.0, 4.0), (44.0, 11.0),
                      hang_depth=4.8, up_thick=2.0, leaflets=5.0, shade_bias=-1)
    render_palm_frond(px, w, h, (19.0, 17.5), (9.0, 20.0), (3.0, 31.0),
                      hang_depth=5.2, up_thick=1.9, leaflets=5.0, shade_bias=-1)
    render_palm_frond(px, w, h, (23.0, 17.5), (34.0, 20.0), (44.0, 32.0),
                      hang_depth=5.2, up_thick=1.9, leaflets=5.0, shade_bias=-1)

    # 4. Three brown coconuts clustered cleanly under the crown
    draw_coconut(px, w, h, 16.8, 20.2, 3.1)
    draw_coconut(px, w, h, 24.4, 20.4, 3.1)
    draw_coconut(px, w, h, 20.6, 22.8, 3.2)

    # 5. Broad hero sideways-sweeping fronds & 3/4 top canopy crown (kept above coconuts near hub)
    crown_guard = (13, 28, 16)
    render_palm_frond(px, w, h, (19.5, 15.0), (9.0, 9.5), (1.5, 20.0),
                      hang_depth=6.2, up_thick=2.4, leaflets=5.5, shade_bias=0,
                      max_y_near_crown=crown_guard)
    render_palm_frond(px, w, h, (22.5, 15.0), (34.5, 9.5), (46.0, 21.0),
                      hang_depth=6.2, up_thick=2.4, leaflets=5.5, shade_bias=0,
                      max_y_near_crown=crown_guard)
    render_palm_frond(px, w, h, (21.0, 14.0), (14.5, 3.5), (6.5, 8.5),
                      hang_depth=4.4, up_thick=2.2, leaflets=4.5, shade_bias=1,
                      max_y_near_crown=crown_guard)
    render_palm_frond(px, w, h, (22.0, 14.0), (29.5, 4.0), (39.5, 9.5),
                      hang_depth=4.4, up_thick=2.1, leaflets=4.5, shade_bias=0,
                      max_y_near_crown=crown_guard)
    render_palm_frond(px, w, h, (21.0, 14.5), (20.5, 5.5), (26.0, 7.5),
                      hang_depth=3.5, up_thick=1.8, leaflets=3.5, shade_bias=1,
                      max_y_near_crown=crown_guard)

    return img


def make_tricorn_hat_pile() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    nv = PAL["navy"]
    yl = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Floor contact shadow
    for x in range(4, 28):
        put_px(px, w, h, x, 15, ink[0] if 6 <= x <= 25 else ink[1])
    for x in range(3, 29):
        put_px(px, w, h, x, 14, ink[0])

    # 2. Top hat (#1) back brim & 3/4 interior + round central crown dome
    for x in range(5, 27):
        back_y = 1 if (x <= 6 or x >= 25) else 2
        put_px(px, w, h, x, back_y - 1, yl[0])
        ochre_c = yl[4] if x <= 14 else (yl[3] if x <= 21 else yl[2])
        put_px(px, w, h, x, back_y, ochre_c)
        for iy in range(back_y + 1, 7):
            # Dark pinched gutters inside left & right back corners
            if x <= 8 or x >= 23:
                put_px(px, w, h, x, iy, nv[0] if (x <= 7 or x >= 24) else nv[1])
            else:
                put_px(px, w, h, x, iy, nv[1])

    # Central round navy crown dome sitting inside the top tricorn
    for y in range(2, 6):
        for x in range(10, 22):
            dx = (x - 15.5) / 6.0
            dy = (y - 4.2) / 2.6
            if dx * dx + dy * dy <= 1.0:
                if y == 2 and (12 <= x <= 15):
                    c = nv[4]
                elif x <= 14 and y <= 3:
                    c = nv[5] if (x in (12, 13) and y == 3) else nv[4]
                elif x <= 17:
                    c = nv[3]
                elif x <= 19:
                    c = nv[2]
                else:
                    c = nv[1]
                put_px(px, w, h, x, y, c)

    # Helper profile for a tricorn front brim (pinched into left, front-center, and right high corners)
    base_y1 = {
        4: 3,
        5: 1, 6: 2, 7: 3, 8: 4,
        9: 5, 10: 5, 11: 5, 12: 5,
        13: 4, 14: 4, 15: 3, 16: 3, 17: 4, 18: 4,
        19: 5, 20: 5, 21: 5, 22: 5,
        23: 4, 24: 3, 25: 2, 26: 1,
        27: 3,
    }

    y2_map = {3: 6, 4: 4, 27: 4, 28: 6}
    for x in range(5, 27):
        y2_map[x] = min(8, base_y1[x] + 3)

    y3_map = {2: 9, 3: 7, 4: 8, 27: 8, 28: 7, 29: 9}
    for x in range(5, 27):
        y3_map[x] = min(11, base_y1[x] + 6)

    def draw_stacked_hat_front(rim_map: dict[int, int], bot_fn, bright_shift: int, draw_top_gutter: bool) -> None:
        xs = sorted(rim_map.keys())
        x_min, x_max = xs[0], xs[-1]
        for x in xs:
            ry = rim_map[x]
            by = bot_fn(x)

            # Side outline on outermost columns
            if x == x_min or x == x_max:
                put_px(px, w, h, x, ry, yl[0])
                for yy in range(ry + 1, by + 1):
                    put_px(px, w, h, x, yy, nv[0])
                continue

            # Ochre binding tracing the front edge
            if x in (15, 16):
                oc = yl[min(5, 5 + bright_shift)] if x == 15 else yl[max(2, 3 + bright_shift)]
            elif x < 15:
                oc = yl[max(2, min(5, 4 + bright_shift))]
            else:
                oc = yl[max(1, min(4, 3 + bright_shift))]
            put_px(px, w, h, x, ry, oc)

            # Pinched corner dark crease on top hat
            if draw_top_gutter and x in (15, 16):
                put_px(px, w, h, x, ry - 1, nv[0])

            # Navy felt front wall below ochre binding
            for yy in range(ry + 1, by):
                if x == 15:
                    fc = nv[max(2, 4 + bright_shift)]
                elif x == 16:
                    fc = nv[1]
                elif x < 15:
                    fc = nv[max(1, 3 + bright_shift)] if yy == ry + 1 else nv[max(1, 2 + bright_shift)]
                else:
                    fc = nv[max(1, 2 + bright_shift)] if yy == ry + 1 else nv[1]
                put_px(px, w, h, x, yy, fc)

            # Dark crease / bottom outline
            put_px(px, w, h, x, by, nv[0])

    # 3. Bottom Hat (#3) resting flat on floor
    def bot3(x: int) -> int:
        if x in (2, 29):
            return 11
        if x in (3, 28):
            return 12
        if x in (4, 5, 26, 27):
            return 13
        return 14

    draw_stacked_hat_front(y3_map, bot3, bright_shift=-1, draw_top_gutter=False)
    put_px(px, w, h, 3, 6, yl[0])
    put_px(px, w, h, 28, 6, yl[0])

    # 4. Middle Hat (#2) nested above Hat #3
    def bot2(x: int) -> int:
        return min(y3_map.get(x, 11) - 1, y2_map[x] + 2) if x not in (15, 16) else y3_map[x] - 1

    draw_stacked_hat_front(y2_map, bot2, bright_shift=0, draw_top_gutter=False)
    put_px(px, w, h, 4, 3, yl[0])
    put_px(px, w, h, 27, 3, yl[0])

    # 5. Top Hat (#1) front brim wall & 3 high pinched corners
    def bot1(x: int) -> int:
        return min(y2_map.get(x, 8) - 1, base_y1[x] + 2) if x not in (15, 16) else y2_map[x] - 1

    draw_stacked_hat_front(base_y1, bot1, bright_shift=0, draw_top_gutter=True)

    # Ensure crisp material-matched dark outlines on exposed corner peaks
    put_px(px, w, h, 5, 0, yl[0])
    put_px(px, w, h, 26, 0, yl[0])
    put_px(px, w, h, 4, 2, yl[0])
    put_px(px, w, h, 27, 2, yl[0])

    return img


def draw_rope_quoit(
    px,
    w: int,
    h: int,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    r_tube: float,
    tilt_x: float = 0.0,
    half: str = "all",
) -> None:
    """Render a thick braided rope torus with 1px straw[0] outline and twisted strand shading."""
    st = PAL["straw"]
    samples = 160
    spine: list[tuple[float, float, float]] = []
    for i in range(samples):
        th = (2.0 * math.pi * i) / samples
        sx = cx + rx * math.cos(th) + tilt_x * math.sin(th)
        sy = cy + ry * math.sin(th)
        spine.append((sx, sy, th))

    inside: list[list[bool]] = [[False] * w for _ in range(h)]
    best_info: list[list[tuple[float, float, float, float]]] = [
        [(999.0, 0.0, 0.0, 0.0)] * w for _ in range(h)
    ]

    for y in range(h):
        for x in range(w):
            best_d = 999.0
            b_sx, b_sy, b_th = 0.0, 0.0, 0.0
            for sx, sy, th in spine:
                d = math.hypot(x - sx, y - sy)
                if d < best_d:
                    best_d = d
                    b_sx, b_sy, b_th = sx, sy, th
            if best_d <= r_tube:
                inside[y][x] = True
                best_info[y][x] = (best_d, b_sx, b_sy, b_th)

    for y in range(h):
        for x in range(w):
            if not inside[y][x]:
                continue
            _, sx, sy, th = best_info[y][x]
            if half == "back" and sy > cy + 0.35:
                continue
            if half == "front" and sy < cy - 0.15:
                continue

            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or not inside[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                px[x, y] = st[0]
                continue

            nx_v = (x - sx) / max(1.0, r_tube)
            ny_v = (y - sy) / max(1.0, r_tube)
            light = -(nx_v * 0.55 + ny_v * 0.75)
            # Braided rope twist ridges around torus
            twist = math.sin(th * 10.0 + (x - y) * 0.65)
            score = light + 0.32 * twist
            if score > 0.45:
                px[x, y] = st[5]
            elif score > 0.15:
                px[x, y] = st[4]
            elif score > -0.18:
                px[x, y] = st[3]
            elif score > -0.48:
                px[x, y] = st[2]
            else:
                px[x, y] = st[1]


def make_pegged_quoit_game() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    wd = PAL["wood"]
    fw = PAL["floorwood"]
    rd = PAL["red"]
    ink = PAL["ink"]

    # 1. Ground contact shadows under board and leaning front quoit
    draw.rectangle([3, 25, 27, 25], fill=ink[0])
    put_px(px, w, h, 3, 25, ink[1])
    put_px(px, w, h, 27, 25, ink[1])
    draw_oval_shadow(px, w, h, 21.0, 29.0, 6.2, 1.8, ink[0], ink[1])

    # 2. Square teak board in strict 3/4 top-down perspective (horizontal front/back edges)
    # Top plane y=10..20 (subtle 2px perspective taper from y=10 to y=20)
    for y in range(10, 21):
        t = (y - 10) / 10.0
        xl = int(round(5 - 2 * t))
        xr = int(round(25 + 2 * t))
        for x in range(xl, xr + 1):
            if y == 10 or x == xl or x == xr:
                px[x, y] = wd[0]
            elif y == 20:
                # Front bevel highlight lip
                px[x, y] = fw[5] if x <= 17 else fw[4]
            elif x == xl + 1:
                px[x, y] = fw[5] if y <= 16 else fw[4]
            else:
                # Warm teak wood grain & plank seams
                if y in (13, 17):
                    px[x, y] = fw[2]
                elif (x + y * 3) % 7 == 0:
                    px[x, y] = fw[2] if x > 18 else fw[3]
                elif x + y < 29:
                    px[x, y] = fw[4]
                else:
                    px[x, y] = fw[3]

    # Front vertical thickness face of teak board (y=21..24, x=3..27)
    for y in range(21, 25):
        for x in range(3, 28):
            if y == 24 or x == 3 or x == 27:
                px[x, y] = wd[0]
            elif x in (10, 18):
                px[x, y] = wd[2]
            elif y == 21:
                px[x, y] = fw[2] if x <= 15 else fw[1]
            else:
                px[x, y] = fw[1] if x <= 13 else wd[2]

    # Cast shadows on board top from peg & flat quoit, and on front face from leaning quoit
    for y in range(13, 20):
        for x in range(8, 24):
            d_ring = ((x - 15.0) / 7.4) ** 2 + ((y - 16.2) / 4.2) ** 2
            in_peg_sh = (16 <= x <= 23) and (14 <= y <= 17)
            if d_ring <= 1.05 or in_peg_sh:
                if px[x, y] not in (wd[0],):
                    px[x, y] = fw[1] if y != 20 else fw[3]

    for y in range(21, 24):
        for x in range(15, 27):
            if px[x, y] != wd[0]:
                px[x, y] = wd[1]

    # 3. Back half of Quoit 1 (thick rope quoit around the peg's foot)
    draw_rope_quoit(px, w, h, cx=14.5, cy=15.5, rx=5.2, ry=2.8, r_tube=2.05, half="back")

    # 4. Short red cylindrical peg rising from board center (x=12..17, y=3..17)
    for x in range(13, 17):
        put_px(px, w, h, x, 3, rd[0])
    # Top circular/oval plane of peg (y=4..5)
    for y in (4, 5):
        put_px(px, w, h, 12, y, rd[0])
        put_px(px, w, h, 17, y, rd[0])
        put_px(px, w, h, 13, y, rd[5])
        put_px(px, w, h, 14, y, rd[5] if y == 4 else rd[4])
        put_px(px, w, h, 15, y, rd[4])
        put_px(px, w, h, 16, y, rd[4] if y == 4 else rd[3])

    # Vertical peg shaft (y=6..17)
    for y in range(6, 18):
        put_px(px, w, h, 12, y, rd[0])
        put_px(px, w, h, 13, y, rd[5] if y <= 8 else rd[4])
        put_px(px, w, h, 14, y, rd[3])
        put_px(px, w, h, 15, y, rd[2])
        put_px(px, w, h, 16, y, rd[1])
        put_px(px, w, h, 17, y, rd[0])

    # 5. Front half of Quoit 1 wrapping cleanly around the peg's foot
    draw_rope_quoit(px, w, h, cx=14.5, cy=15.5, rx=5.2, ry=2.8, r_tube=2.05, half="front")

    # 6. Quoit 2 leaning against the board's front edge
    draw_rope_quoit(px, w, h, cx=21.0, cy=23.5, rx=4.2, ry=3.8, r_tube=1.95, tilt_x=-0.4, half="all")

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_dir>")

    random.seed(1337)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-coconut-palm", (48, 48), make_coconut_palm()),
        ("fa-tricorn-hat-pile", (32, 16), make_tricorn_hat_pile()),
        ("fa-pegged-quoit-game", (32, 32), make_pegged_quoit_game()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()