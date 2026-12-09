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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {rgb for cols in RAMPS.values() for rgb in cols}


def c_rgba(ramp, idx):
    r, g, b = RAMPS[ramp][idx]
    return (r, g, b, 255)


def intersect_closed_cylinder(ox, oy, oz, vx, vy, vz, ax, ay, s0, s1, radius):
    best_t = None
    best_hit = None

    o_a = ox * ax + oy * ay
    v_a = vx * ax + vy * ay

    opx = ox - o_a * ax
    opy = oy - o_a * ay
    opz = oz

    vpx = vx - v_a * ax
    vpy = vy - v_a * ay
    vpz = vz

    qa = vpx * vpx + vpy * vpy + vpz * vpz
    qb = opx * vpx + opy * vpy + opz * vpz
    qc = opx * opx + opy * opy + opz * opz - radius * radius
    disc = qb * qb - qa * qc

    if disc >= 0.0 and qa > 1e-9:
        sd = math.sqrt(disc)
        for t in ((-qb - sd) / qa, (-qb + sd) / qa):
            px = ox + t * vx
            py = oy + t * vy
            pz = oz + t * vz
            s_val = px * ax + py * ay
            if s0 <= s_val <= s1:
                nx = (px - s_val * ax) / radius
                ny = (py - s_val * ay) / radius
                nz = pz / radius
                if nx * vx + ny * vy + nz * vz <= 1e-5:
                    if best_t is None or t < best_t:
                        best_t = t
                        best_hit = (t, px, py, pz, nx, ny, nz, s_val, "rim")

    if abs(v_a) > 1e-9:
        for s_cap, sign in ((s0, -1.0), (s1, 1.0)):
            nx = sign * ax
            ny = sign * ay
            nz = 0.0
            if nx * vx + ny * vy <= 0.0:
                t = (s_cap - o_a) / v_a
                px = ox + t * vx
                py = oy + t * vy
                pz = oz + t * vz
                dx = px - s_cap * ax
                dy = py - s_cap * ay
                if dx * dx + dy * dy <= radius * radius:
                    if best_t is None or t < best_t:
                        best_t = t
                        best_hit = (t, px, py, pz, nx, ny, nz, s_cap, "cap")

    return best_hit


def draw_wire_spool():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Strict 3/4 top-down orthographic camera
    alpha = math.radians(36.0)
    sa = math.sin(alpha)
    ca = math.cos(alpha)
    u0, v0 = 15.0, 14.4

    # Horizontal cable reel angled slightly in yaw so both circular wooden flanges show as ellipses
    theta = math.radians(23.0)
    ax = math.cos(theta)
    ay = math.sin(theta)
    e1x, e1y = -ay, ax

    r_flange = 10.2
    r_wire = 7.75
    s_inner = 6.5
    s_outer = 8.7

    # Top-left-front directional light
    lx, ly, lz = -0.52, -0.48, 0.71
    l_norm = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / l_norm, ly / l_norm, lz / l_norm

    vx, vy, vz = 0.0, ca, -sa

    grid = [[None for _ in range(w)] for _ in range(h)]

    for py_i in range(h):
        for px_i in range(w):
            du = (px_i + 0.5) - u0
            dv = (py_i + 0.5) - v0
            ox = du
            oy = -dv * sa
            oz = -dv * ca

            hit_left = intersect_closed_cylinder(
                ox, oy, oz, vx, vy, vz, ax, ay, -s_outer, -s_inner, r_flange
            )
            hit_right = intersect_closed_cylinder(
                ox, oy, oz, vx, vy, vz, ax, ay, s_inner, s_outer, r_flange
            )
            hit_wire = intersect_closed_cylinder(
                ox, oy, oz, vx, vy, vz, ax, ay, -s_inner, s_inner, r_wire
            )

            chosen = None
            part_id = None
            for pid, cand in (("left_wood", hit_left), ("right_wood", hit_right), ("copper", hit_wire)):
                if cand is not None:
                    if chosen is None or cand[0] < chosen[0]:
                        chosen = cand
                        part_id = pid

            if chosen is None:
                continue

            t, wx, wy, wz, nx, ny, nz, s_val, sub = chosen
            ndotl = nx * lx + ny * ly + nz * lz
            q1 = wx * e1x + wy * e1y
            q2 = wz

            if part_id in ("left_wood", "right_wood"):
                rad = math.sqrt(q1 * q1 + q2 * q2)
                plank_coord = q2 - 0.32 * q1
                seam_dist = min(
                    abs(plank_coord + 4.4),
                    abs(plank_coord),
                    abs(plank_coord - 4.4),
                )

                if sub == "rim":
                    if ndotl > 0.62:
                        shade = 5
                    elif ndotl > 0.34:
                        shade = 4
                    elif ndotl > 0.04:
                        shade = 3
                    elif ndotl > -0.32:
                        shade = 2
                    else:
                        shade = 1
                    if seam_dist < 0.45 and shade > 1:
                        shade -= 1
                else:
                    # Planar elliptical wooden flange face (solid planked timber, no dark hole)
                    grad = (-0.42 * q1 + 0.58 * q2) / r_flange
                    if part_id == "left_wood":
                        if grad > 0.42:
                            shade = 4
                        elif grad > -0.10:
                            shade = 3
                        elif grad > -0.52:
                            shade = 2
                        else:
                            shade = 1
                        # Bevel highlight on upper-left wooden rim edge
                        if rad > r_flange - 1.5 and grad > 0.20:
                            shade = min(5, shade + 1)
                        # Crisp plank board seams across the wooden disc
                        if seam_dist < 0.46:
                            shade = max(1, shade - 1)
                        elif 0.46 <= seam_dist < 0.92 and plank_coord < 4.4 and grad > -0.25:
                            shade = min(4, shade + 1)
                    else:
                        # Inner face of back-right wooden flange with ambient occlusion around wire drum
                        if rad < r_wire + 1.15:
                            shade = 1
                        elif grad > 0.30:
                            shade = 4
                        elif grad > -0.18:
                            shade = 3
                        else:
                            shade = 2
                        if seam_dist < 0.46 and shade > 1:
                            shade -= 1

                grid[py_i][px_i] = ("soil", shade, t, part_id)

            else:
                # Many thin copper wire windings wrapped tightly between the flanges
                pitch = 2.16
                u_coil = (s_val + s_inner) / pitch
                coil_idx = int(math.floor(u_coil))
                frac = u_coil - coil_idx
                is_crown = frac < 0.54

                # Slight variation per coil so wound wire layers look organic
                layer_bias = 0.04 if (coil_idx % 3 == 1) else (-0.03 if (coil_idx % 4 == 2) else 0.0)
                lit = ndotl + layer_bias

                if is_crown:
                    if lit > 0.75:
                        shade = 5
                    elif lit > 0.46:
                        shade = 4
                    elif lit > 0.12:
                        shade = 3
                    elif lit > -0.24:
                        shade = 2
                    else:
                        shade = 1
                else:
                    if lit > 0.78:
                        shade = 4
                    elif lit > 0.44:
                        shade = 3
                    elif lit > 0.10:
                        shade = 2
                    else:
                        shade = 1

                # Ambient shadow tucking into both wooden flanges
                if s_val < -s_inner + 0.85 or s_val > s_inner - 0.85:
                    shade = max(1, shade - 1)

                grid[py_i][px_i] = ("orange", shade, t, part_id)

    # Material-specific darkest-shade outlines and internal depth-separation creases
    final_px = [[None for _ in range(w)] for _ in range(h)]
    for y in range(h):
        for x in range(w):
            cell = grid[y][x]
            if cell is None:
                continue
            ramp, shade, t, part_id = cell
            ext_edge = False
            overlaps_copper = False
            touches_back_wood = False

            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + dx, y + dy
                if not (0 <= nx_i < w and 0 <= ny_i < h) or grid[ny_i][nx_i] is None:
                    ext_edge = True
                else:
                    ncell = grid[ny_i][nx_i]
                    if part_id == "left_wood" and ncell[3] == "copper" and (ncell[2] - t) > 0.8:
                        overlaps_copper = True
                    if part_id == "copper" and ncell[3] == "right_wood":
                        touches_back_wood = True

            if ext_edge:
                shade = 0
            elif overlaps_copper:
                shade = 0 if y >= 14 else 1
            elif touches_back_wood and y >= 14:
                shade = min(shade, 1)

            final_px[y][x] = c_rgba(ramp, shade)

    # Ground contact shadow on the floor plane (Z = -r_flange)
    for y in range(h):
        for x in range(w):
            if final_px[y][x] is not None:
                continue
            du = (x + 0.5) - u0
            dv = (y + 0.5) - v0
            ox = du
            oy = -dv * sa
            oz = -dv * ca
            t_floor = (-r_flange - oz) / vz
            fx = ox
            fy = oy + t_floor * vy

            fs = fx * ax + fy * ay
            fq = fx * e1x + fy * e1y

            d_left = ((fs + 7.5) / 2.5) ** 2 + ((fq - 0.3) / 4.3) ** 2
            d_right = ((fs - 7.5) / 2.5) ** 2 + ((fq - 0.3) / 4.3) ** 2
            under_drum = (-6.8 <= fs <= 6.8) and (abs(fq - 0.5) <= 2.3)

            if d_left <= 0.58 or d_right <= 0.58 or ((-6.2 <= fs <= 6.2) and abs(fq - 0.5) <= 1.15):
                final_px[y][x] = c_rgba("asphalt", 0)
            elif d_left <= 1.0 or d_right <= 1.0 or under_drum:
                final_px[y][x] = c_rgba("asphalt", 1)

    # Write main spool and contact shadow to image
    for y in range(h):
        for x in range(w):
            if final_px[y][x] is not None:
                draw.point((x, y), fill=final_px[y][x])

    # Loose copper wire end emerging from the lower windings and curving on the ground
    wire_pts = [
        (15, 21, 2),
        (15, 22, 3),
        (16, 23, 4),
        (16, 24, 4),
        (17, 25, 4),
        (18, 26, 4),
        (19, 27, 4),
        (20, 27, 5),
        (21, 28, 5),
        (22, 28, 4),
        (23, 28, 4),
        (24, 28, 3),
        (25, 27, 3),
        (26, 27, 4),
        (27, 26, 4),
    ]
    wire_coords = {(wx, wy) for wx, wy, _ in wire_pts}

    # Subtle contact shadow under the loose wire on the ground
    for wx, wy, _ in wire_pts[5:]:
        sy = wy + 2
        if 0 <= wx < w and 0 <= sy < h and grid[sy][wx] is None and (wx, sy) not in wire_coords:
            draw.point((wx, sy), fill=c_rgba("asphalt", 0))

    # Material-matched dark copper outline around the loose wire tail
    for wx, wy, _ in wire_pts[2:]:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx_i, ny_i = wx + dx, wy + dy
            if 0 <= nx_i < w and 0 <= ny_i < h:
                if (nx_i, ny_i) not in wire_coords and grid[ny_i][nx_i] is None:
                    draw.point((nx_i, ny_i), fill=c_rgba("orange", 0))

    # Bright metallic copper core of the loose wire
    for wx, wy, shade in wire_pts:
        draw.point((wx, wy), fill=c_rgba("orange", shade))

    return img


def draw_slag_clinker():
    random.seed(42)
    w, h = 16, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Low, wide, irregular sharp-edged glassy black slag lump in 3/4 view:
    # - Single asymmetric sharp peak on upper-left (no twin frog-eye bumps, no boxy camera body)
    # - Bubbly upper crust plane (~40% height) with 3 small dark vesicles & catchlight rims
    # - Sharp obsidian-like lower fracture facets with 3 thin green-blue glints scattered unevenly
    charmap = {
        "0": c_rgba("kuro", 0),     # darkest glassy charcoal material outline & bubble pits
        "1": c_rgba("kuro", 1),     # deep glossy black front/right obsidian facets
        "2": c_rgba("kuro", 2),     # dark charcoal slag facet
        "3": c_rgba("kuro", 3),     # top-left lit slag crust plane
        "4": c_rgba("kuro", 4),     # sharp glassy ridge highlight & bubble rim catchlight
        "5": c_rgba("kuro", 5),     # crisp top-left obsidian crest specular
        "a": c_rgba("glass", 2),    # deep blue-green glassy fracture shade
        "b": c_rgba("teal", 2),     # bottle-green-teal glassy glint mid-dark
        "c": c_rgba("glass", 3),    # thin blue-green glint midtone
        "d": c_rgba("teal", 3),     # bright green-blue fracture glint
        "e": c_rgba("teal", 4),     # crisp pale green-blue glassy edge glint
        "s": c_rgba("ink", 0),      # inner opaque ground contact shadow
        "t": c_rgba("asphalt", 0),  # outer soft opaque ground contact shadow
    }

    rows = [
        "................",
        "................",
        "................",
        "....000.........",
        "...045300.......",
        "..0330432000....",
        ".0343322032200..",
        ".04ec2433203210.",
        "0321b42112211110",
        "02111211011dc110",
        "01ca11011121a10.",
        ".01110011011100.",
        "..000s000s000st.",
        "...tsstssssstt..",
        "................",
        "................",
    ]

    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                draw.point((x, y), fill=charmap[ch])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wire-spool", (32, 32), draw_wire_spool()),
        ("fa-slag-clinker", (16, 16), draw_slag_clinker()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()