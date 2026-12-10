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
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def cos_interp(a: float, b: float, t: float) -> float:
    t = max(0.0, min(1.0, t))
    return a + (b - a) * 0.5 * (1.0 - math.cos(math.pi * t))


def violin_half_width(s: float) -> float:
    """Smooth shaped violin case profile along length s in [0, 29.0]."""
    if s < 0.0 or s > 29.0:
        return -1.0
    if s <= 5.2:
        # Round lower body end cap
        u = (s - 5.2) / 5.2
        return 7.25 * math.sqrt(max(0.0, 1.0 - u * u))
    if s <= 11.2:
        # Lower body curving smoothly into narrow waist
        return cos_interp(7.25, 3.55, (s - 5.2) / 6.0)
    if s <= 15.6:
        # Narrow waist curving out to smaller upper body
        return cos_interp(3.55, 5.45, (s - 11.2) / 4.4)
    if s <= 20.1:
        # Upper body shoulders tapering smoothly into long neck end
        return cos_interp(5.45, 2.25, (s - 15.6) / 4.5)
    if s <= 26.8:
        # Long slender neck compartment
        return cos_interp(2.25, 2.12, (s - 20.1) / 6.7)
    # Smoothly rounded neck end cap (no knob/bulb so it never reads as a bone)
    u = (s - 26.8) / 2.2
    return 2.12 * math.sqrt(max(0.0, 1.0 - u * u))


def screen_to_case(px: float, py: float) -> tuple[float, float]:
    """Map screen coordinates (px, py) to violin-case local ground plane (s, t)."""
    cx, cy = 15.3, 12.6
    s0 = 14.3
    y_scale = 0.72
    theta = math.radians(-20.0)
    cos_a = math.cos(theta)
    sin_a = math.sin(theta)

    dx = px - cx
    dy = (py - cy) / y_scale
    ds = dx * cos_a + dy * sin_a
    t = -dx * sin_a + dy * cos_a
    return s0 + ds, t


def draw_violin_case() -> Image.Image:
    random.seed(42)
    W, H = 32, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    dw = PAL["darkwood"]
    wd = PAL["wood"]
    fw = PAL["floorwood"]
    yl = PAL["yellow"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Supersampled binary mask for ultra-smooth 3/4 top plane of the violin case
    top_mask = [[False] * H for _ in range(W)]
    sub = 5
    thresh = (sub * sub) // 2 + 1
    for x in range(W):
        for y in range(H):
            hits = 0
            for sx in range(sub):
                for sy in range(sub):
                    fx = x + (sx + 0.5) / sub
                    fy = y + (sy + 0.5) / sub
                    s, t = screen_to_case(fx, fy)
                    hw = violin_half_width(s)
                    if hw >= 0.0 and abs(t) <= hw:
                        hits += 1
            if hits >= thresh:
                top_mask[x][y] = True

    # Clean up any 1-pixel spurs on the top plane mask
    for _ in range(2):
        to_clear = []
        for x in range(W):
            for y in range(H):
                if not top_mask[x][y]:
                    continue
                nbrs = 0
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < W and 0 <= ny < H and top_mask[nx][ny]:
                        nbrs += 1
                if nbrs <= 1:
                    to_clear.append((x, y))
        for x, y in to_clear:
            top_mask[x][y] = False

    # Column bounds of top plane and vertical extrusion for 3/4 front face
    y_top_min = {}
    y_rim = {}
    for x in range(W):
        ys = [y for y in range(H) if top_mask[x][y]]
        if ys:
            ymin, ymax = min(ys), max(ys)
            y_top_min[x] = ymin
            y_rim[x] = ymax
            for y in range(ymin, ymax + 1):
                top_mask[x][y] = True

    def wall_height_for_x(x: int) -> int:
        return 6 if x <= 21 else 5

    solid_mask = [[False] * H for _ in range(W)]
    wall_mask = [[False] * H for _ in range(W)]
    for x in range(W):
        if x not in y_rim:
            continue
        wh = wall_height_for_x(x)
        for y in range(y_top_min[x], min(H, y_rim[x] + wh + 1)):
            solid_mask[x][y] = True
            if not top_mask[x][y]:
                wall_mask[x][y] = True

    # 2. Ground contact shadow (opaque dark ramp shades only)
    for x in range(W):
        for y in range(H):
            if not solid_mask[x][y]:
                continue
            if y + 1 < H and not solid_mask[x][y + 1]:
                draw.point((x, y + 1), fill=ink[0])
            if x + 1 < W and y + 1 < H and not solid_mask[x + 1][y + 1]:
                if px[x + 1, y + 1][3] == 0:
                    draw.point((x + 1, y + 1), fill=pav[0])

    # 3. Shade the 3/4 top plane (arched dark wooden lid, top-left lighting)
    for x in range(W):
        if x not in y_rim:
            continue
        for y in range(y_top_min[x], y_rim[x] + 1):
            # Outer silhouette outline against background
            is_outer = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < W and 0 <= ny < H) or not solid_mask[nx][ny]:
                    is_outer = True
                    break
            if is_outer:
                px[x, y] = dw[0]
                continue

            s, t = screen_to_case(x + 0.5, y + 0.5)
            hw = max(1.0, violin_half_width(s))
            r = t / hw  # -1 = top-left lit edge, +1 = bottom-right front rim

            # Front edge bevel where lid meets the vertical front face
            if y == y_rim[x] and (y + 1 < H and wall_mask[x][y + 1]):
                px[x, y] = dw[5] if x <= 19 else dw[4]
                continue

            # Inner top-left wood rim highlight just inside the top outline
            if y == y_top_min[x] + 1 and 2.0 <= s <= 27.0:
                px[x, y] = wd[4] if s <= 19.5 else dw[5]
                continue

            # Domed lid shading + subtle longitudinal wood grain
            grain = math.sin(t * 2.1 + s * 0.28)
            in_bout_crown = (3.2 <= s <= 8.8) or (13.2 <= s <= 17.6)

            if -0.62 <= r <= -0.22 and in_bout_crown:
                col = wd[5] if (grain > 0.35 and s < 16.5) else wd[4]
            elif r < -0.10:
                col = wd[4] if (in_bout_crown and grain > 0.2) else dw[5]
            elif r < 0.32:
                col = dw[5] if (grain > 0.45 and s < 20.0) else dw[4]
            elif r < 0.72:
                col = dw[3] if grain > -0.35 else dw[2]
            else:
                col = dw[2]

            px[x, y] = col

    # 4. Shade the vertical front face (depth, closed lid seam, material volume)
    y_seam = {}
    for x in range(W):
        if x not in y_rim:
            continue
        wh = wall_height_for_x(x)
        y0 = y_rim[x]
        y_seam[x] = y0 + 2

        for d in range(1, wh + 1):
            y = y0 + d
            if y >= H or not wall_mask[x][y]:
                continue

            # Outer boundary of the vertical wall gets darkwood[0] outline
            left_out = (x - 1 < 0) or not solid_mask[x - 1][y]
            right_out = (x + 1 >= W) or not solid_mask[x + 1][y]
            bot_out = (y + 1 >= H) or not solid_mask[x][y + 1]

            if left_out or right_out or bot_out or d == wh:
                px[x, y] = dw[0]
                continue

            # Horizontal lighting falloff (brighter on left-facing lower bout, darker toward right/bottom)
            lit_curve = x in (4, 5, 6, 7, 15, 16)
            deep_right = x >= 23

            if d == 1:
                # Upper lid skirt above seam
                px[x, y] = dw[4] if lit_curve else (dw[2] if deep_right else dw[3])
            elif d == 2:
                # Closed case lid seam running continuously along the side wall
                px[x, y] = dw[0]
            elif d == 3:
                # Lower case lip catching subtle light just below seam
                px[x, y] = dw[3] if not deep_right else dw[2]
            elif d == 4:
                px[x, y] = dw[2] if not deep_right else dw[1]
            else:
                px[x, y] = dw[1]

    # 5. Draw two brass latches straddling the closed seam (lower bout & upper bout)
    latch_xs = [8, 19]
    for lx in latch_xs:
        for dx_l in (0, 1):
            cx_l = lx + dx_l
            if cx_l not in y_seam:
                continue
            ys = y_seam[cx_l]
            is_left = dx_l == 0
            # Top plate on lid
            if 0 <= ys - 1 < H:
                px[cx_l, ys - 1] = yl[5] if is_left else yl[3]
            # Clasp bridge across the seam
            if 0 <= ys < H:
                px[cx_l, ys] = yl[4] if is_left else yl[2]
            # Lower catch plate
            if 0 <= ys + 1 < H:
                px[cx_l, ys + 1] = yl[3] if is_left else yl[1]
            # Dark brass bottom outline
            if 0 <= ys + 2 < H:
                px[cx_l, ys + 2] = yl[0]
        # Subtle cast shadow to the right of each latch on the dark wood wall
        sx_r = lx + 2
        if sx_r in y_seam:
            for sy_off in (0, 1):
                sy_r = y_seam[sx_r] + sy_off
                if 0 <= sy_r < H and wall_mask[sx_r][sy_r]:
                    px[sx_r, sy_r] = dw[0]

    # 6. Draw the curved saddle-leather handle across the waist (x = 12..17)
    hx_l, hx_r = 12, 17
    if hx_l in y_seam and hx_r in y_seam:
        yl_stud = y_seam[hx_l] + 1
        yr_stud = y_seam[hx_r] + 1

        # Brass handle mounting brackets/studs on lower case wall below the seam
        px[hx_l, yl_stud] = yl[4]
        px[hx_l, yl_stud + 1] = fw[2]
        px[hx_l, yl_stud + 2] = fw[0]

        px[hx_r, yr_stud] = yl[3]
        px[hx_r, yr_stud + 1] = fw[1]
        px[hx_r, yr_stud + 2] = fw[0]

        prev_grip_y = yl_stud + 1
        for hx in range(hx_l + 1, hx_r):
            frac = (hx - hx_l) / float(hx_r - hx_l)
            base_y = yl_stud * (1.0 - frac) + yr_stud * frac
            bow = 1.65 * math.sin(math.pi * frac)
            grip_top = int(round(base_y + bow))

            # Dark recess gap between arched leather grip and wooden case wall
            for gy in range(y_seam[hx] + 1, grip_top):
                if 0 <= gy < H:
                    px[hx, gy] = dw[0]

            # Thick leather strap: top highlight, rich mid-leather face, dark leather outline
            top_col = fw[4] if hx <= 14 else fw[3]
            mid_col = fw[2] if hx <= 14 else fw[1]
            if 0 <= grip_top < H:
                px[hx, grip_top] = top_col
            if 0 <= grip_top + 1 < H:
                px[hx, grip_top + 1] = mid_col
            if 0 <= grip_top + 2 < H:
                px[hx, grip_top + 2] = fw[0]
            # Contact shadow directly beneath protruding handle arch
            if 0 <= grip_top + 3 < H and px[hx, grip_top + 3][3] == 0:
                px[hx, grip_top + 3] = ink[0]

            # Close any vertical step on the dark leather bottom outline
            if grip_top < prev_grip_y and 0 <= prev_grip_y + 1 < H:
                if px[hx, prev_grip_y + 1] not in (fw[1], fw[2], fw[3], fw[4]):
                    px[hx, prev_grip_y + 1] = fw[0]
            prev_grip_y = grip_top

        # Close right bracket bottom step cleanly
        if prev_grip_y > yr_stud + 1 and 0 <= yr_stud + 3 < H:
            px[hx_r, yr_stud + 3] = fw[0]

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-elven-willow-violin-case"
    sprite = draw_violin_case()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()