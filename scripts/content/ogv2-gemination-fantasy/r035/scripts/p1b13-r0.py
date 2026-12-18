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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def cubic_bezier(p0, p1, p2, p3, steps=80):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (
            mt * mt * mt * p0[0]
            + 3 * mt * mt * t * p1[0]
            + 3 * mt * t * t * p2[0]
            + t * t * t * p3[0]
        )
        y = (
            mt * mt * mt * p0[1]
            + 3 * mt * mt * t * p1[1]
            + 3 * mt * t * t * p2[1]
            + t * t * t * p3[1]
        )
        pts.append((x, y, t))
    return pts


def quad_bezier(p0, p1, p2, steps=60):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        pts.append((x, y, t))
    return pts


def sample_tube_field(w, h, samples):
    """Return mask dict {(x,y): (nx, ny, r, t)} for pixels inside tube samples (cx, cy, r, t)."""
    field = {}
    for y in range(h):
        for x in range(w):
            best_sd = 999.0
            best_info = None
            for cx, cy, r, t in samples:
                dx = x - cx
                dy = y - cy
                d = math.hypot(dx, dy)
                sd = d - r
                if sd < best_sd:
                    best_sd = sd
                    best_info = (dx, dy, r, t, sd)
            if best_sd <= 0.0 and best_info is not None:
                field[(x, y)] = best_info

    # Clean isolated 1-neighbor pimples on thick tubes
    cleaned = dict(field)
    for (x, y), (dx, dy, r, t, sd) in list(field.items()):
        if r >= 1.5 and sd > -0.32:
            nbrs = sum(
                1
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                if (nx, ny) in field
            )
            if nbrs <= 1:
                del cleaned[(x, y)]
    return cleaned


def draw_ellipse_shadow(px, w, h, cx, cy, rx, ry, outer_col, inner_col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            val = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if val <= 0.48:
                put(px, w, h, x, y, inner_col)
            elif val <= 1.0:
                if 0 <= x < w and 0 <= y < h and px[x, y][3] == 0:
                    put(px, w, h, x, y, outer_col)


def build_pretzel_back_chair():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    fw = PAL["floorwood"]  # 6 shades: 0..5
    dw = PAL["darkwood"]   # 6 shades: 0..5
    sh = PAL["asphalt"]    # contact shadow

    # 1. Contact shadows under all four splayed feet + soft floor shadow
    draw_ellipse_shadow(px, w, h, 15.5, 44.2, 9.5, 1.8, sh[1], sh[1])
    draw_ellipse_shadow(px, w, h, 8.0, 40.0, 2.5, 1.2, sh[1], sh[0])
    draw_ellipse_shadow(px, w, h, 23.0, 40.0, 2.5, 1.2, sh[1], sh[0])
    draw_ellipse_shadow(px, w, h, 4.8, 45.2, 2.7, 1.3, sh[1], sh[0])
    draw_ellipse_shadow(px, w, h, 26.2, 45.2, 2.7, 1.3, sh[1], sh[0])

    # 2. Rear splayed legs (y=35..40)
    for y in range(35, 41):
        t = (y - 35) / 5.0
        xl = int(round(9.2 - 1.7 * t))
        xr = int(round(20.0 + 1.7 * t))
        # Back-left leg (3px wide)
        put(px, w, h, xl, y, fw[0])
        put(px, w, h, xl + 1, y, fw[2] if y < 40 else fw[0])
        put(px, w, h, xl + 2, y, fw[0])
        # Back-right leg (3px wide)
        put(px, w, h, xr, y, fw[0])
        put(px, w, h, xr + 1, y, fw[1] if y < 40 else fw[0])
        put(px, w, h, xr + 2, y, fw[0])

    # 3. Curved bentwood hoop stretcher under seat (y=38..41, x=6..25)
    stretcher_pts = quad_bezier((5.5, 39.0), (15.5, 41.2), (25.5, 39.0), 40)
    stretcher_samples = [(x, y, 1.25, t) for (x, y, t) in stretcher_pts]
    st_field = sample_tube_field(w, h, stretcher_samples)
    for (x, y), (dx, dy, r, t, _) in st_field.items():
        is_out = any(
            (nx, ny) not in st_field
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_out:
            put(px, w, h, x, y, fw[0])
        else:
            put(px, w, h, x, y, fw[3] if x < 16 else fw[2])

    # 4. Front splayed legs (y=35..45)
    for y in range(35, 46):
        t = (y - 35) / 10.0
        xl = int(round(5.2 - 2.2 * t))
        xr = int(round(23.0 + 2.2 * t))
        # Front-left leg (4px wide)
        if y == 45:
            for k in range(4):
                put(px, w, h, xl + k, y, fw[0])
        else:
            put(px, w, h, xl, y, fw[0])
            put(px, w, h, xl + 1, y, fw[4] if y < 42 else fw[3])
            put(px, w, h, xl + 2, y, fw[2] if y > 36 else fw[1])
            put(px, w, h, xl + 3, y, fw[0])
        # Front-right leg (4px wide)
        if y == 45:
            for k in range(4):
                put(px, w, h, xr + k, y, fw[0])
        else:
            put(px, w, h, xr, y, fw[0])
            put(px, w, h, xr + 1, y, fw[3] if y > 36 else fw[1])
            put(px, w, h, xr + 2, y, fw[1])
            put(px, w, h, xr + 3, y, fw[0])

    # 5. Dark square seat in 3/4 perspective (top plane y=22..32, front apron y=33..36)
    for y in range(22, 33):
        t = (y - 22) / 10.0
        x_left = int(round(6.5 - 2.5 * t))
        x_right = 31 - x_left
        for x in range(x_left, x_right + 1):
            if y == 22 or x == x_left or x == x_right:
                put(px, w, h, x, y, dw[0])
            elif y == 23:
                put(px, w, h, x, y, dw[5] if x < 18 else dw[4])
            elif y == 32:
                put(px, w, h, x, y, dw[5] if x < 15 else (dw[4] if x < 23 else dw[3]))
            elif x == x_left + 1:
                put(px, w, h, x, y, dw[5] if y < 29 else dw[4])
            elif x == x_right - 1:
                put(px, w, h, x, y, dw[3] if y < 28 else dw[2])
            else:
                # Contoured recessed square seat cushion/panel
                in_top_shadow = y == 24 or x == x_left + 2
                if in_top_shadow:
                    put(px, w, h, x, y, dw[1] if (y == 24 and x == x_left + 2) else dw[2])
                else:
                    # Subtle woven/pressed texture + top-left swell highlight
                    swell = (x < 18 and 26 <= y <= 30)
                    tex = ((x + y) % 3 == 0) and (25 <= y <= 30) and (x_left + 3 <= x <= x_right - 3)
                    if swell and not tex:
                        put(px, w, h, x, y, dw[4])
                    elif tex:
                        put(px, w, h, x, y, dw[2])
                    else:
                        put(px, w, h, x, y, dw[3])

    # Front thickness / apron of dark square seat (y=33..36, x=4..27)
    for y in range(33, 37):
        for x in range(4, 28):
            if y == 33:
                put(px, w, h, x, y, dw[0] if (x == 4 or x == 27) else dw[1])
            elif y == 36 or x == 4 or x == 27:
                put(px, w, h, x, y, dw[0])
            else:
                col = dw[2] if x < 15 else dw[1]
                put(px, w, h, x, y, col)
    # Corner joinery pegs on seat apron
    put(px, w, h, 6, 34, fw[3])
    put(px, w, h, 25, 34, fw[2])

    # 6. Rear mounting stiles anchoring pretzel loop onto rear corners of seat
    stile_samples = []
    for p in quad_bezier((6.8, 16.5), (7.2, 20.0), (7.8, 23.6), 30):
        stile_samples.append((p[0], p[1], 1.72, p[2]))
    for p in quad_bezier((24.2, 16.5), (23.8, 20.0), (23.2, 23.6), 30):
        stile_samples.append((p[0], p[1], 1.72, p[2]))
    stile_field = sample_tube_field(w, h, stile_samples)
    for (x, y), (dx, dy, r, t, _) in stile_field.items():
        is_out = any(
            (nx, ny) not in stile_field
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_out:
            put(px, w, h, x, y, fw[0])
        else:
            put(px, w, h, x, y, fw[4] if dx < -0.1 else (fw[3] if dx < 0.5 else fw[2]))

    # Cast shadow on seat top directly in front of rear stiles & bottom arch
    for x in (7, 8, 9, 14, 15, 16, 17, 22, 23, 24):
        put(px, w, h, x, 24, dw[1])

    # 7. Honey bentwood pretzel loop back (y=2..23)
    r_tube = 1.86
    base_curves = [
        # Bottom arch up around left lobe
        cubic_bezier((15.5, 21.2), (9.2, 21.2), (5.0, 17.8), (4.5, 12.0), 60),
        cubic_bezier((4.5, 12.0), (4.1, 6.0), (6.4, 3.3), (9.8, 3.5), 60),
        # Left lobe curving down-right through center (under-strand)
        cubic_bezier((9.8, 3.5), (12.6, 3.8), (13.8, 6.6), (15.5, 10.5), 50),
        quad_bezier((15.5, 10.5), (17.5, 13.5), (20.2, 15.0), 40),
        # Bottom arch up around right lobe
        cubic_bezier((15.5, 21.2), (21.8, 21.2), (26.0, 17.8), (26.5, 12.0), 60),
        cubic_bezier((26.5, 12.0), (26.9, 6.0), (24.6, 3.3), (21.2, 3.5), 60),
        # Start of right lobe descending curve
        quad_bezier((21.2, 3.5), (19.0, 3.8), (17.5, 6.4), 35),
    ]
    base_samples = []
    for seg in base_curves:
        for cx, cy, t in seg:
            base_samples.append((cx, cy, r_tube, t))
    base_field = sample_tube_field(w, h, base_samples)

    def shade_bentwood(x, y, dx, dy, r):
        dot = (-0.65 * dx - 0.76 * dy) / max(0.8, r)
        if dot > 0.42 and y < 14 and x < 23:
            return fw[5]
        if dot > 0.12:
            return fw[4]
        if dot > -0.25:
            return fw[3]
        if dot > -0.58:
            return fw[2]
        return fw[1]

    for (x, y), (dx, dy, r, t, _) in base_field.items():
        # Blend seamlessly into mounting stiles where interior overlaps
        union_check = (20 <= y <= 22) and ((6 <= x <= 9) or (22 <= x <= 25))
        is_out = any(
            (nx, ny) not in base_field and not (union_check and (nx, ny) in stile_field)
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_out:
            put(px, w, h, x, y, fw[0])
        else:
            put(px, w, h, x, y, shade_bentwood(x, y, dx, dy, r))

    # Layer B: Right folded arm tip overlapping right outer frame
    rtip_pts = quad_bezier((18.6, 14.2), (21.0, 15.4), (23.6, 15.8), 40)
    rtip_samples = [(cx, cy, 1.78, t) for (cx, cy, t) in rtip_pts]
    rtip_field = sample_tube_field(w, h, rtip_samples)
    union_rtip = set(base_field.keys()) | set(rtip_field.keys())
    for (x, y), (dx, dy, r, t, _) in rtip_field.items():
        ref = union_rtip if t < 0.30 else rtip_field
        is_out = any(
            (nx, ny) not in ref
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_out:
            put(px, w, h, x, y, fw[0])
        else:
            put(px, w, h, x, y, shade_bentwood(x, y, dx, dy, r))

    # Layer C: Over-crossing center strand & left folded arm tip
    over_pts = cubic_bezier((18.2, 5.2), (16.6, 8.2), (14.4, 13.6), (7.4, 15.8), 75)
    over_samples = [(cx, cy, r_tube if t < 0.75 else 1.78, t) for (cx, cy, t) in over_pts]
    over_field = sample_tube_field(w, h, over_samples)
    union_over = set(base_field.keys()) | set(over_field.keys())
    for (x, y), (dx, dy, r, t, _) in over_field.items():
        ref = union_over if t < 0.22 else over_field
        is_out = any(
            (nx, ny) not in ref
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_out:
            put(px, w, h, x, y, fw[0])
        else:
            put(px, w, h, x, y, shade_bentwood(x, y, dx, dy, r))

    # Wood dowel highlights on folded pretzel arm tips
    put(px, w, h, 8, 15, fw[5])
    put(px, w, h, 23, 15, fw[5])

    return img


def build_checkered_peel_table():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cd = PAL["cedar"]    # 7 shades: 0..6 (bread peel tabletop + stubby handle)
    wd = PAL["wood"]     # 7 shades: 0..6 (low trestle base)
    rd = PAL["red"]      # 6 shades: 0..5 (gingham checks)
    cr = PAL["cream"]    # 7 shades: 0..6 (gingham checks)
    sh = PAL["asphalt"]  # contact shadow

    # 1. Contact shadow under trestle table feet & stretcher
    draw_ellipse_shadow(px, w, h, 19.5, 28.8, 15.5, 1.5, sh[1], sh[1])
    draw_ellipse_shadow(px, w, h, 7.0, 28.6, 4.2, 1.4, sh[1], sh[0])
    draw_ellipse_shadow(px, w, h, 32.0, 28.6, 4.2, 1.4, sh[1], sh[0])

    # 2. Low wooden trestle base (y=17..28)
    # Rear trestle posts peeking behind front legs
    for y in range(17, 27):
        for x in range(9, 12):
            put(px, w, h, x, y, wd[0] if x in (9, 11) or y == 26 else wd[1])
        for x in range(27, 30):
            put(px, w, h, x, y, wd[0] if x in (27, 29) or y == 26 else wd[1])

    # Low horizontal stretcher beam with protruding tusk-tenons (y=22..25, x=3..36)
    for y in range(22, 26):
        for x in range(3, 37):
            if y in (22, 25) or x in (3, 36):
                put(px, w, h, x, y, wd[0])
            elif y == 23:
                put(px, w, h, x, y, wd[4] if x < 10 else wd[3])
            else:
                put(px, w, h, x, y, wd[2] if x < 28 else wd[1])
    # Wooden wedge pegs outside trestle legs
    put(px, w, h, 4, 21, wd[0])
    put(px, w, h, 4, 22, wd[5])
    put(px, w, h, 4, 26, wd[0])
    put(px, w, h, 35, 21, wd[0])
    put(px, w, h, 35, 22, wd[4])
    put(px, w, h, 35, 26, wd[0])

    # Front splayed trestle legs (left x=5..8 -> 4..7, right x=30..33 -> 31..34, y=17..28)
    for y in range(17, 29):
        t = (y - 17) / 11.0
        xl = int(round(5.4 - 1.4 * t))
        xr = int(round(30.2 + 1.4 * t))
        for k in range(4):
            if y == 28 or k in (0, 3):
                put(px, w, h, xl + k, y, wd[0])
                put(px, w, h, xr + k, y, wd[0])
            else:
                col_l = wd[1] if y == 17 else (wd[4] if k == 1 else wd[3])
                col_r = wd[1] if y == 17 else (wd[3] if k == 1 else wd[2])
                put(px, w, h, xl + k, y, col_l)
                put(px, w, h, xr + k, y, col_r)

    # Under-apron trestle bearer bar right beneath peel blade (y=17, x=5..34)
    for x in range(5, 35):
        put(px, w, h, x, 17, wd[0] if x in (5, 34) else wd[1])

    # 3. Broad wooden bread peel tabletop + projecting stubby handle (x=2..46)
    peel_span = {}
    for x in range(2, 47):
        if x == 2:
            peel_span[x] = (6, 12, 1)
        elif x == 3:
            peel_span[x] = (4, 13, 1)
        elif 4 <= x <= 32:
            peel_span[x] = (3, 14, 2)
        elif x == 33:
            peel_span[x] = (3, 14, 2)
        elif x == 34:
            peel_span[x] = (4, 13, 2)
        elif x == 35:
            peel_span[x] = (5, 13, 2)
        elif x == 36:
            peel_span[x] = (6, 12, 2)
        elif 37 <= x <= 40:
            peel_span[x] = (7, 11, 2)
        elif 41 <= x <= 44:
            peel_span[x] = (6, 11, 2)
        elif x == 45:
            peel_span[x] = (7, 11, 2)
        else:
            peel_span[x] = (8, 10, 1)

    peel_top_mask = set()
    peel_front_mask = set()
    for x, (yt, yb, th) in peel_span.items():
        for y in range(yt, yb + 1):
            peel_top_mask.add((x, y))
        for y in range(yb + 1, yb + th + 1):
            peel_front_mask.add((x, y))
    peel_all = peel_top_mask | peel_front_mask

    for (x, y) in peel_top_mask:
        is_out = any(
            (nx, ny) not in peel_all
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        yt, yb, _ = peel_span[x]
        if is_out and y != yb:
            put(px, w, h, x, y, cd[0])
        elif x in (2, 3) and is_out:
            put(px, w, h, x, y, cd[0])
        else:
            # Baker's beveled left blade edge highlight + top-left lighting + wood grain
            if x <= 5:
                put(px, w, h, x, y, cd[6] if y < 11 else cd[5])
            elif y == yt + 1 and x < 34:
                put(px, w, h, x, y, cd[5])
            elif y == yb:
                # Front lip bevel highlight before vertical drop
                put(px, w, h, x, y, cd[5] if x < 28 else cd[4])
            else:
                grain_hi = ((y == 6 and 7 <= x <= 32 and x % 7 < 4) or (y == 9 and 6 <= x <= 43 and (x + 2) % 8 < 3))
                grain_lo = ((y == 8 and 6 <= x <= 35 and (x + 3) % 9 < 3) or (y == 12 and 6 <= x <= 33 and x % 6 < 2))
                if grain_hi:
                    put(px, w, h, x, y, cd[5])
                elif grain_lo:
                    put(px, w, h, x, y, cd[3])
                else:
                    put(px, w, h, x, y, cd[4] if x < 38 else cd[3])

    for (x, y) in peel_front_mask:
        is_bot_or_side = any(
            (nx, ny) not in peel_all
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1))
        )
        if is_bot_or_side:
            put(px, w, h, x, y, cd[0])
        else:
            put(px, w, h, x, y, cd[2] if x < 30 else cd[1])

    # Hanging hole punched through the stubby peel handle knob (x=42..43, y=8..9)
    put(px, w, h, 42, 8, cd[0])
    put(px, w, h, 43, 8, cd[0])
    put(px, w, h, 44, 8, cd[1])
    put(px, w, h, 42, 9, cd[0])
    put(px, w, h, 43, 9, (0, 0, 0, 0))
    put(px, w, h, 44, 9, cd[0])
    put(px, w, h, 42, 10, cd[5])
    put(px, w, h, 43, 10, cd[0])

    # 4. Checked cloth draped over front of peel table (x=8..30, y=6..24)
    # Subtle 1px cast shadow from cloth onto exposed wood to its right and stretcher below
    for y in range(7, 16):
        if (31, y) in peel_top_mask:
            put(px, w, h, 31, y, cd[2])
        elif (31, y) in peel_front_mask and y == 15:
            put(px, w, h, 31, y, cd[1])
    for x in range(9, 31):
        if px[x, 24][3] == 255:
            put(px, w, h, x, 24, wd[0])

    def check_cell_type(x, y):
        cx = max(0, min(6, (x - 9) // 3))
        if y <= 14:
            ry = max(0, (y - 7) // 2)
        else:
            ry = 4 + (y - 15) // 3
        p = (cx % 2) + (ry % 2)
        return p  # 0 = cream, 1 = mid rose-red weave, 2 = deep red

    def hem_y(x):
        # Gentle woven pleat wave along bottom front edge (y=23..24)
        cx = (x - 9) // 3
        return 24 if (cx % 2 == 0) else 23

    for x in range(8, 31):
        yb_cloth = hem_y(x) if 9 <= x <= 29 else 23
        for y in range(6, yb_cloth + 1):
            cell = check_cell_type(min(29, max(9, x)), max(7, y))
            dark_out = cr[0] if cell == 0 else rd[0]
            soft_edge = cr[1] if cell == 0 else rd[1]

            # Outlines: soft resting edge on tabletop, crisp dark outline on hanging front drop
            if y == 6:
                if 9 <= x <= 29:
                    put(px, w, h, x, y, soft_edge)
                continue
            if x == 8 or x == 30:
                put(px, w, h, x, y, soft_edge if y <= 14 else dark_out)
                continue
            if y == yb_cloth:
                put(px, w, h, x, y, dark_out)
                continue

            # Pleat trough shading on hanging front face
            in_pleat_shadow = (y >= 15) and (((x - 9) % 6) in (3, 4))
            is_fold_lip = (y == 14)

            if cell == 0:  # Cream square
                if is_fold_lip:
                    col = cr[6]
                elif y <= 13:
                    col = cr[5] if x < 24 else cr[4]
                else:
                    col = cr[3] if (in_pleat_shadow or y >= 21) else cr[4]
            elif cell == 1:  # Mid rose-red gingham square
                if is_fold_lip:
                    col = rd[5]
                elif y <= 13:
                    col = rd[4]
                else:
                    col = rd[2] if (in_pleat_shadow or y >= 21) else rd[3]
            else:  # Deep red gingham square
                if is_fold_lip:
                    col = rd[4]
                elif y <= 13:
                    col = rd[3]
                else:
                    col = rd[1] if (in_pleat_shadow or y >= 21) else rd[2]

            put(px, w, h, x, y, col)

    return img


def build_sausage_link_crock():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cr = PAL["cream"]     # 7 shades: 0..6 (squat cream stoneware crock)
    dw = PAL["darkwood"]  # 6 shades: 0..5 (dark glazed rim & interior)
    br = PAL["brick"]     # 7 shades: 0..6 (plump russet sausages)
    sh = PAL["asphalt"]   # contact shadow

    # 1. Floor contact shadow
    draw_ellipse_shadow(px, w, h, 15.5, 28.4, 9.8, 1.9, sh[1], sh[0])

    # 2. Squat cream stoneware crock body (y=11..28) + side lug ears (y=15..19)
    hw_by_y = {
        11: 10.5,
        12: 10.7,
        13: 11.0,
        14: 11.3,
        15: 11.6,
        16: 11.8,
        17: 11.9,
        18: 11.9,
        19: 11.8,
        20: 11.7,
        21: 11.5,
        22: 11.1,
        23: 10.6,
        24: 10.0,
        25: 9.2,
        26: 8.2,
        27: 6.9,
        28: 5.2,
    }
    crock_mask = set()
    for y, hw in hw_by_y.items():
        xl = int(math.ceil(15.5 - hw))
        xr = int(math.floor(15.5 + hw))
        for x in range(xl, xr + 1):
            crock_mask.add((x, y))

    # Stoneware side lug ears
    ear_left = set()
    ear_right = set()
    for y in range(15, 20):
        xmin = 2 if 16 <= y <= 18 else 3
        xmax = 29 if 16 <= y <= 18 else 28
        for x in range(xmin, 5):
            ear_left.add((x, y))
        for x in range(27, xmax + 1):
            ear_right.add((x, y))

    full_crock = crock_mask | ear_left | ear_right
    crock_shade_idx = {}

    for (x, y) in full_crock:
        is_out = any(
            (nx, ny) not in full_crock
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_out and y >= 13:
            put(px, w, h, x, y, cr[0])
            crock_shade_idx[(x, y)] = 0
        elif (x, y) in ear_left and x <= 3:
            idx = 5 if y == 16 else (4 if y == 17 else 2)
            put(px, w, h, x, y, cr[idx])
            crock_shade_idx[(x, y)] = idx
        elif (x, y) in ear_right and x >= 28:
            idx = 3 if y == 16 else (2 if y == 17 else 1)
            put(px, w, h, x, y, cr[idx])
            crock_shade_idx[(x, y)] = idx
        else:
            # Cylindrical + spherical lighting on squat cream belly
            nx = (x - 15.5) / 11.5
            ny = (y - 18.5) / 9.5
            light = -0.68 * nx - 0.42 * ny + 0.30
            if 7 <= x <= 9 and 16 <= y <= 20:
                idx = 6  # ceramic glaze specular glint
            elif light > 0.56:
                idx = 5
            elif light > 0.24:
                idx = 4
            elif light > -0.06:
                idx = 3
            elif light > -0.34:
                idx = 2
            else:
                idx = 1
            # Subtle potter's wheel groove band near lower belly (y=24)
            if y == 24 and idx >= 2:
                idx -= 1
            put(px, w, h, x, y, cr[idx])
            crock_shade_idx[(x, y)] = idx

    # 3. Back half of dark glazed rim & dark interior mouth (ellipse around (15.5, 9.8))
    rim_outer = set()
    rim_inner = set()
    for y in range(4, 16):
        for x in range(3, 29):
            do = ((x - 15.5) / 11.3) ** 2 + ((y - 9.8) / 4.7) ** 2
            di = ((x - 15.5) / 8.5) ** 2 + ((y - 9.5) / 3.0) ** 2
            if do <= 1.0:
                rim_outer.add((x, y))
            if di <= 1.0:
                rim_inner.add((x, y))
    rim_ring = rim_outer - rim_inner

    def draw_rim_pixel(x, y):
        is_outer_edge = any(
            (nx, ny) not in rim_outer
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        is_inner_edge = any(
            (nx, ny) in rim_inner
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outer_edge or (is_inner_edge and y <= 9):
            put(px, w, h, x, y, dw[0])
        else:
            if y >= 12 and 7 <= x <= 14:
                put(px, w, h, x, y, dw[5] if y == 13 else dw[4])
            elif x < 16 and y < 14:
                put(px, w, h, x, y, dw[4] if y in (6, 12, 13) else dw[3])
            else:
                put(px, w, h, x, y, dw[3] if y == 13 else dw[2])

    for (x, y) in rim_inner:
        put(px, w, h, x, y, dw[0] if y <= 8 else dw[1])
    for (x, y) in rim_ring:
        draw_rim_pixel(x, y)

    # 4. Helper to draw a plump russet sausage link with tapered ends & glossy specular
    def make_sausage_samples(pts, r_max):
        samples = []
        for cx, cy, t in pts:
            taper = 0.48 + 0.52 * (math.sin(math.pi * t) ** 0.55)
            samples.append((cx, cy, r_max * taper, t))
        return samples

    def render_sausage(field, clip_y_max=None):
        for (x, y), (dx, dy, r, t, _) in field.items():
            if clip_y_max is not None and y > clip_y_max:
                continue
            is_out = any(
                (nx, ny) not in field
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            if is_out:
                put(px, w, h, x, y, br[0])
            else:
                dot = (-0.65 * dx - 0.75 * dy) / max(0.75, r)
                if dot > 0.46 and 0.25 <= t <= 0.75:
                    col = br[6]
                elif dot > 0.18:
                    col = br[5]
                elif dot > -0.14:
                    col = br[4]
                elif dot > -0.45:
                    col = br[3]
                else:
                    col = br[2] if dot > -0.7 else br[1]
                put(px, w, h, x, y, col)

    # Heaped coiled sausages nestled inside the crock mouth
    in_s1 = sample_tube_field(
        w, h, make_sausage_samples(quad_bezier((10.0, 7.2), (15.5, 3.8), (21.0, 7.2), 45), 2.35)
    )
    in_s2 = sample_tube_field(
        w, h, make_sausage_samples(quad_bezier((8.0, 9.8), (12.2, 7.6), (16.4, 9.8), 40), 2.20)
    )
    in_s3 = sample_tube_field(
        w, h, make_sausage_samples(quad_bezier((15.0, 9.8), (19.2, 7.8), (23.0, 9.8), 40), 2.20)
    )
    render_sausage(in_s1, clip_y_max=12)
    render_sausage(in_s2, clip_y_max=12)
    render_sausage(in_s3, clip_y_max=12)
    # Interior butcher's twine tie
    put(px, w, h, 15, 8, cr[5])
    put(px, w, h, 16, 9, cr[3])

    # 5. Redraw front half of rolled dark rim OVER interior sausages so they sit inside crock
    for (x, y) in rim_ring:
        if y >= 11 or (y == 10 and (x <= 6 or x >= 25)):
            draw_rim_pixel(x, y)

    # Shadow right under rolled dark rim onto upper cream belly
    for x in range(5, 27):
        for y in range(13, 17):
            if (x, y) in crock_shade_idx and (x, y - 1) in rim_outer and (x, y) not in rim_outer:
                idx = crock_shade_idx[(x, y)]
                if idx > 0:
                    new_idx = max(1, idx - 2)
                    put(px, w, h, x, y, cr[new_idx])
                    crock_shade_idx[(x, y)] = new_idx

    # 6. Three plump russet sausage links looping over the dark rim and resting against front
    link1 = sample_tube_field(
        w, h, make_sausage_samples(quad_bezier((9.8, 10.2), (7.3, 14.0), (10.3, 18.6), 45), 2.38)
    )
    link3 = sample_tube_field(
        w, h, make_sausage_samples(quad_bezier((21.2, 10.2), (23.7, 14.0), (20.7, 18.6), 45), 2.38)
    )
    link2 = sample_tube_field(
        w, h, make_sausage_samples(quad_bezier((11.0, 19.3), (15.5, 23.0), (20.0, 19.3), 45), 2.48)
    )

    front_links_all = set(link1.keys()) | set(link2.keys()) | set(link3.keys())

    # Cast shadow from the three front links onto the cream crock belly
    for (x, y) in front_links_all:
        sx, sy = x + 1, y + 1
        if (sx, sy) in crock_shade_idx and (sx, sy) not in rim_outer:
            idx = crock_shade_idx[(sx, sy)]
            if idx > 0:
                put(px, w, h, sx, sy, cr[max(1, idx - 2)])

    render_sausage(link1)
    render_sausage(link3)
    render_sausage(link2)

    # Pinched butcher's twine knots connecting the 3 front links
    put(px, w, h, 10, 19, cr[5])
    put(px, w, h, 11, 18, cr[4])
    put(px, w, h, 20, 18, cr[5])
    put(px, w, h, 21, 19, cr[3])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pretzel-back-chair", (32, 48), build_pretzel_back_chair()),
        ("fa-checkered-peel-table", (48, 32), build_checkered_peel_table()),
        ("fa-sausage-link-crock", (32, 32), build_sausage_link_crock()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()