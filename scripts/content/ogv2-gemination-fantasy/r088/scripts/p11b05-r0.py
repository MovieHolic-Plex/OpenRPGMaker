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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put_px(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put_px(img, x, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: RGB ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                )


def rot_x(v: tuple[float, float, float], deg: float) -> tuple[float, float, float]:
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    return (v[0], v[1] * c - v[2] * s, v[1] * s + v[2] * c)


def rot_y(v: tuple[float, float, float], deg: float) -> tuple[float, float, float]:
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    return (v[0] * c - v[2] * s, v[1], v[0] * s + v[2] * c)


def dot3(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def draw_scallop_bass_drum() -> Image.Image:
    """
    32x32 3/4 top-down angled bass drum lying on its side on an oak wooden cradle stand.
    Features a recessed cream hide drumhead facing front-left at an angle, five broad
    scallops along its brass rim, and blue scallop shell motifs painted on the blue barrel.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    blue = PAL["blue"]
    cool = PAL["coolwhite"]
    cream = PAL["cream"]
    brass = PAL["yellow"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Grounded opaque contact shadow beneath stand feet and drum cradle
    draw.polygon([(3, 29), (9, 27), (21, 28), (29, 23), (29, 25), (20, 30), (4, 30)], fill=sh_soft)
    hline(img, 4, 8, 29, sh_dark)
    hline(img, 14, 19, 29, sh_dark)
    hline(img, 15, 19, 30, sh_soft)
    hline(img, 24, 28, 24, sh_dark)
    hline(img, 20, 24, 26, sh_dark)

    # 2. Rear & under-drum oak stand elements (behind cylinder body)
    # Horizontal cross-tie linking front-left and front-right oak feet under the front hoop
    hline(img, 7, 15, 26, wood[4])
    hline(img, 7, 15, 27, wood[2])
    hline(img, 7, 15, 28, wood[0])

    # Rear-right oak cradle leg & foot
    draw.rectangle([23, 20, 28, 24], fill=wood[0])
    hline(img, 24, 27, 21, wood[5])
    put_px(img, 24, 21, wood[6])
    hline(img, 24, 25, 22, wood[4])
    hline(img, 26, 27, 22, wood[2])
    hline(img, 24, 25, 23, wood[3])
    hline(img, 26, 27, 23, wood[1])

    # Diagonal oak stretcher rail connecting front-right foot (18, 27) to rear-right foot (25, 23)
    rail_pts = [
        (18, 26), (19, 26), (20, 25), (21, 25), (22, 24), (23, 24), (24, 23),
    ]
    for rx, ry in rail_pts:
        put_px(img, rx, ry - 1, wood[0])
        put_px(img, rx, ry, wood[5])
        put_px(img, rx, ry + 1, wood[3])
        put_px(img, rx, ry + 2, wood[0])

    # Front-left oak trestle foot (juts out cleanly to bottom-left of front drum rim)
    for x in range(3, 9):
        for y in range(24, 30):
            if (x == 3 and y < 25) or (y == 24 and x < 5):
                continue
            put_px(img, x, y, wood[0])
    hline(img, 5, 7, 25, wood[6])
    hline(img, 4, 6, 26, wood[5])
    put_px(img, 7, 26, wood[3])
    hline(img, 4, 6, 27, wood[4])
    put_px(img, 7, 27, wood[2])
    hline(img, 4, 6, 28, wood[3])
    put_px(img, 7, 28, wood[1])

    # 3. 3D CSG raycast of the tilted 3/4 bass drum cylinder
    # Local basis transformed by slight upward drum tilt (6 deg), yaw (36 deg), and 3/4 camera pitch (36 deg)
    def to_cam(v: tuple[float, float, float]) -> tuple[float, float, float]:
        # Tilt front slightly up (+Z front rises toward -Y), yaw back-right, view from 36 deg top-down
        v1 = (v[0], v[1] * math.cos(math.radians(6)) - v[2] * math.sin(math.radians(6)),
              v[1] * math.sin(math.radians(6)) + v[2] * math.cos(math.radians(6)))
        v2 = rot_y(v1, -36.0)
        rad_el = math.radians(36.0)
        ce, se = math.cos(rad_el), math.sin(rad_el)
        return (v2[0], v2[1] * ce + v2[2] * se, -v2[1] * se + v2[2] * ce)

    e_u = to_cam((0.0, 0.0, -1.0))  # Front-to-rear cylinder axis
    e_r = to_cam((1.0, 0.0, 0.0))   # Drum local right
    e_v = to_cam((0.0, -1.0, 0.0))  # Drum local up

    cx0, cy0 = 16.0, 15.1

    def front_hoop_outer(theta: float) -> float:
        # 5 exact broad scallops around the entire 2*pi circumference
        return 8.85 + 1.15 * abs(math.cos(2.5 * (theta - 0.18)))

    def classify_point(X: float, Y: float, Z: float) -> tuple[str | None, float, float, float]:
        p = (X, Y, Z)
        u = dot3(p, e_u)
        rc = dot3(p, e_r)
        vc = dot3(p, e_v)
        r = math.hypot(rc, vc)
        theta = math.atan2(rc, vc)

        # Front scalloped brass hoop
        if -6.4 <= u <= -4.25:
            ro = front_hoop_outer(theta)
            if 7.45 <= r <= ro:
                return ("front_hoop", u, r, theta)

        # Five short brass lug brackets gripping the edge of the shell at the 5 scallop peaks
        if (-4.25 < u <= -3.35) or (3.65 <= u < 4.55):
            lobe = abs(math.cos(2.5 * (theta - 0.18)))
            if lobe > 0.90 and 8.3 <= r <= 9.15:
                return ("lug", u, r, theta)

        # Recessed cream hide drumhead
        if -5.05 <= u <= -3.8 and r <= 7.55:
            return ("head", u, r, theta)

        # Rear brass hoop
        if 4.55 <= u <= 6.25 and r <= 9.05:
            return ("rear_hoop", u, r, theta)

        # Cylindrical blue painted shell
        if -4.25 < u < 4.55 and r <= 8.55:
            return ("shell", u, r, theta)

        return (None, u, r, theta)

    hits: dict[tuple[int, int], tuple[str, float, float, float, float, float, float]] = {}
    for py in range(32):
        Y = (py + 0.5) - cy0
        for px in range(32):
            X = (px + 0.5) - cx0
            z = 14.0
            while z >= -14.0:
                mat, u, r, theta = classify_point(X, Y, z)
                if mat is not None:
                    hits[(px, py)] = (mat, u, r, theta, X, Y, z)
                    break
                z -= 0.08

    # Light vector from top-left-front
    lx, ly, lz = -0.52, -0.68, 0.51

    def painted_scallop_motif(u: float, theta: float) -> int | None:
        """
        Returns shade offset for 3 painted fluted blue scallop shells on the drum barrel:
        2 = bright shell highlight, 1 = mid light-blue shell fan, -1 = fluted dark rib groove.
        """
        for tc, uc in ((-0.08, 0.15), (0.78, 0.10), (1.64, 0.15)):
            dth = theta - tc
            if abs(dth) > 0.44:
                continue
            ds = 8.55 * dth
            du = u - uc
            # Hinge toward rear (+du), fluted fan opening toward front (-du)
            dx = 2.75 - du
            dy = ds
            if dx < -0.15 or dx > 5.55:
                continue
            # Small hinge ears at rear base of scallop shell
            if 0.0 <= dx <= 1.05 and abs(dy) <= 1.35:
                return 2 if dy < 0.2 else 1
            rf = math.hypot(dx, dy * 0.94)
            af = math.atan2(dy, dx)
            if abs(af) > 0.70 or rf < 0.35:
                continue
            wave = math.cos(af * (2.0 * math.pi / 0.46))
            rmax = 4.35 + 0.65 * wave
            if rf <= rmax:
                if wave < -0.35 and rf > 1.45:
                    return -1
                if dy < -0.3 or rf > rmax - 0.85:
                    return 2
                return 1
        return None

    drum_pixels: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for (px, py), (mat, u, r, theta, X, Y, Z) in hits.items():
        # Check outer drum silhouette for crisp material-matched dark outline
        is_silhouette = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (px + dx, py + dy) not in hits:
                is_silhouette = True
                break

        # Radial normal on cylinder in camera coords
        nx = math.cos(theta) * e_v[0] + math.sin(theta) * e_r[0]
        ny = math.cos(theta) * e_v[1] + math.sin(theta) * e_r[1]
        nz = math.cos(theta) * e_v[2] + math.sin(theta) * e_r[2]
        ndotl = nx * lx + ny * ly + nz * lz

        if mat in ("front_hoop", "rear_hoop", "lug"):
            if is_silhouette:
                col = brass[0]
            elif mat == "front_hoop" and u < -5.85 and r > 7.75:
                # Front flat bevel of scalloped brass rim
                if theta < -0.8:
                    col = brass[4]
                elif theta < 0.7:
                    col = brass[5] if abs(math.cos(2.5 * (theta - 0.18))) > 0.75 else brass[4]
                elif theta < 1.9:
                    col = brass[3]
                else:
                    col = brass[2]
            elif mat == "front_hoop" and r < 7.85:
                # Inner rim wall surrounding the recessed cream drumhead
                col = brass[1] if (theta > -0.7 and theta < 1.5) else brass[3]
            else:
                # Outer curved brass band & rear hoop
                if u > -4.45 and mat == "front_hoop":
                    col = brass[1] if ndotl < 0.2 else brass[2]
                elif ndotl > 0.58:
                    col = brass[5]
                elif ndotl > 0.28:
                    col = brass[4]
                elif ndotl > -0.05:
                    col = brass[3]
                elif ndotl > -0.35:
                    col = brass[2]
                else:
                    col = brass[1]

        elif mat == "head":
            if is_silhouette:
                col = cream[0]
            else:
                # Cast shadow ray toward top-left light to see if front brass hoop overhangs
                in_rim_shadow = False
                for step in range(1, 14):
                    t = step * 0.22
                    smat, _, _, _ = classify_point(X + lx * t, Y + ly * t, Z + lz * t)
                    if smat == "front_hoop":
                        in_rim_shadow = True
                        break

                if in_rim_shadow:
                    col = cream[2] if r > 6.5 else cream[3]
                elif r > 7.05:
                    col = cream[3] if theta > 0.4 else cream[2]
                else:
                    # Subtle directional hide shading + faint inner drumhead ring
                    rc_local = r * math.sin(theta)
                    vc_local = r * math.cos(theta)
                    grad = -0.55 * rc_local + 0.65 * vc_local
                    ring = 3.1 <= r <= 3.9 and theta > -0.4
                    if ring:
                        col = cream[4]
                    elif grad > 2.4:
                        col = cream[6]
                    elif grad > -2.2:
                        col = cream[5]
                    else:
                        col = cream[4]

        else:  # "shell"
            if is_silhouette:
                col = blue[0]
            elif u < -3.95 or u > 4.25:
                # Subtle dark seam next to front & rear brass hoops
                col = blue[0] if ndotl < 0.0 else blue[1]
            else:
                motif = painted_scallop_motif(u, theta)
                if motif is not None:
                    if motif == -1:
                        col = blue[2] if ndotl > 0.15 else blue[1]
                    elif motif == 2:
                        col = cool[4] if ndotl > 0.32 else blue[5]
                    else:
                        col = blue[5] if ndotl > 0.22 else blue[4]
                else:
                    if ndotl > 0.50:
                        col = blue[3]
                    elif ndotl > 0.08:
                        col = blue[2]
                    else:
                        col = blue[1]

        drum_pixels[(px, py)] = col

    for (px, py), col in drum_pixels.items():
        put_px(img, px, py, col)

    # 4. Front-right oak cradle saddle & sturdy square-cut oak foot (hugs front-lower shell)
    for x in range(14, 21):
        for y in range(25, 31):
            if (x == 14 and y == 25) or (x == 20 and y == 25) or (y == 30 and (x == 14 or x == 20)):
                continue
            put_px(img, x, y, wood[0])
    # Cradle cheek curving slightly up to grip the blue shell behind the front rim
    put_px(img, 16, 24, wood[0])
    put_px(img, 17, 24, wood[0])
    put_px(img, 18, 24, wood[0])
    put_px(img, 16, 25, wood[6])
    put_px(img, 17, 25, wood[5])
    put_px(img, 18, 25, wood[4])
    hline(img, 15, 17, 26, wood[5])
    hline(img, 18, 19, 26, wood[3])
    hline(img, 15, 17, 27, wood[4])
    hline(img, 18, 19, 27, wood[2])
    hline(img, 15, 17, 28, wood[3])
    hline(img, 18, 19, 28, wood[2])
    hline(img, 15, 17, 29, wood[3])
    hline(img, 18, 19, 29, wood[1])

    return img


def draw_row_map(
    img: Image.Image,
    y0: int,
    x0: int,
    rows: list[str],
    legend: dict[str, tuple[int, int, int, int]],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in legend:
                put_px(img, x0 + dx, y0 + dy, legend[ch])


def draw_boat_hook_coat_tree() -> Image.Image:
    """
    32x48 3/4 top-down harbor coat tree: a tall turned ash-wood upright pole rising from
    a 4-arm wooden cross base with a square blue center hub, three thick ash & brass boat
    hooks fixed near its top with blunt curling brass tips, and a single ochre sailor's
    coat with collar, storm flap, and hanging sleeves draped over the front hook.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ash = PAL["cedar"]
    blue = PAL["blue"]
    brass = PAL["yellow"]
    ochre = PAL["orange"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Grounded opaque contact shadow under the 4-arm cross base
    hline(img, 5, 11, 41, sh_soft)
    hline(img, 16, 23, 41, sh_soft)
    draw.rectangle([9, 43, 19, 45], fill=sh_soft)
    hline(img, 10, 17, 44, sh_dark)
    hline(img, 3, 9, 46, sh_soft)
    hline(img, 4, 8, 45, sh_dark)
    hline(img, 19, 25, 46, sh_soft)
    hline(img, 20, 24, 45, sh_dark)

    # 2. Cross base + square harbor-blue center foot block (3/4 top-down view)
    base_legend = {
        "a": ash[0],
        "b": ash[1],
        "c": ash[2],
        "d": ash[3],
        "e": ash[4],
        "f": ash[5],
        "g": ash[6],
        "0": blue[0],
        "1": blue[1],
        "2": blue[2],
        "3": blue[3],
        "4": blue[4],
        "5": blue[5],
    }
    # Width 23 (x = 3..25), y = 37..46
    base_rows = [
        "..aaaa...........aaaa..",  # y=37 back-left & back-right cross-arms
        ".affeea.00000000.aeeea.",  # y=38
        ".addcca.05444330.accca.",  # y=39 square blue hub top plane
        "..aaaaa0544443310aaaaa.",  # y=40
        ".....aa0332221110aa....",  # y=41 square blue hub front face
        "...aaff0332221110eeaa..",  # y=42 front-left & front-right cross-arms splaying out
        ".aagffe0222111110eedca.",  # y=43
        "aagffeda00000000adccba.",  # y=44
        "aaddccaa........aaccba.",  # y=45 vertical front thickness of cross-arm feet
        ".aaaaaa..........aaaaa.",  # y=46
    ]
    draw_row_map(img, 37, 3, base_rows, base_legend)

    # 3. Single tall upright ash pole (x = 12..15, continuous from cross base to finial)
    for y in range(11, 40):
        put_px(img, 12, y, ash[0])
        put_px(img, 13, y, ash[5] if y < 28 else ash[4])
        put_px(img, 14, y, ash[3])
        put_px(img, 15, y, ash[0])
    # Small turned wooden base collar & side gussets anchoring pole into the blue square hub
    put_px(img, 11, 38, ash[0])
    put_px(img, 11, 39, ash[4])
    put_px(img, 16, 38, ash[0])
    put_px(img, 16, 39, ash[2])
    hline(img, 13, 14, 39, ash[4])
    hline(img, 12, 15, 40, ash[0])

    # 4. Turned ash finial, brass mounting collar, and 3 splaying ash & brass boat hooks (y = 2..13)
    top_legend = {
        "a": ash[0],
        "b": ash[1],
        "c": ash[2],
        "d": ash[3],
        "e": ash[4],
        "f": ash[5],
        "g": ash[6],
        "0": brass[0],
        "1": brass[1],
        "2": brass[2],
        "3": brass[3],
        "4": brass[4],
        "5": brass[5],
    }
    # Width 28 (x = 2..29), y = 2..13
    # Left hook (x=2..10), central finial & collar (x=11..16), front hook (x=15..20), right hook (x=17..29)
    top_rows = [
        "...........aa......00.......",  # y=2  pole finial top & right hook pike tip
        "..........agfa....0530......",  # y=3
        ".....00..aggdba...0420......",  # y=4  left hook pike tip
        "....0530.afdcba...0430..000.",  # y=5  right hook curled tip top
        "....0420..adca..aaa420..0530",  # y=6  right ash stave & blunt brass curl
        "000.043aa.afda.afff320..0420",  # y=7  left ash stave & collar neck
        "0530042ffa055420ddd3443220..",  # y=8  left blunt brass curl & brass collar top
        "0420031ffd043210aaa011110...",  # y=9
        "0454320ddc043210.0540000....",  # y=10 front boat hook blunt brass tip curling up!
        ".02220.aa.a0110a04430.......",  # y=11
        "..000......aefa.a3320.......",  # y=12 front ash & brass hook base holding coat
        "...........aeda..020........",  # y=13
    ]
    draw_row_map(img, 2, 2, top_rows, top_legend)

    # 5. Ochre sailor's oilskin coat draped over the front hook (x = 14..28, y = 13..34)
    # Offset right of the upright ash pole so x=12..13 of the pole remains clearly visible alongside it
    coat_legend = {
        "0": ochre[0],
        "1": ochre[1],
        "2": ochre[2],
        "3": ochre[3],
        "4": ochre[4],
        "5": ochre[5],
        "B": brass[5],  # brass storm-flap buttons
        "b": brass[3],
    }
    # Width 15 (x = 14..28), y = 13..34
    coat_rows = [
        "..000..000.....",  # y=13 collar wrapping around front brass hook
        ".0551004430....",  # y=14 dark inner neck opening & lit 3/4 collar rolls
        ".05443444320...",  # y=15 broad 3/4 top shoulders
        "0544443333320..",  # y=16
        "04434432332320.",  # y=17 left & right sleeves separating from torso
        "043144B13213210",  # y=18 top brass button on vertical storm flap
        "043144323213210",  # y=19
        "043144323213210",  # y=20
        "043143323212210",  # y=21
        "043043323212210",  # y=22
        "033043B13212210",  # y=23 middle brass button
        "032043323210321",  # y=24(fix trailing outline below)
    ]
    # Replace with complete 22-row crisp coat map (each row exactly 15 chars, x = 14..28)
    coat_rows = [
        "..000..000.....",  # y=13
        ".0551004430....",  # y=14
        ".05443444320...",  # y=15
        "0544443333320..",  # y=16
        "04434432332320.",  # y=17
        "043144B13213210",  # y=18 button 1
        "043144323213210",  # y=19
        "043144323213210",  # y=20
        "043143323212210",  # y=21
        "043043323212210",  # y=22
        "033043B13212210",  # y=23 button 2
        "032043323210320",  # y=24
        "032043323210320",  # y=25
        "021033322210210",  # y=26 left sleeve cuff band
        "010033322210210",  # y=27 left sleeve dark cuff opening
        ".00033B12210100",  # y=28 button 3 & right sleeve cuff opening
        "...03332221200.",  # y=29 coat skirt below sleeves
        "..043332221210.",  # y=30
        "..043332221210.",  # y=31
        "..033321221210.",  # y=32
        "..02221012110..",  # y=33 split front hem notch
        "...0000.0000...",  # y=34 boxy oilskin hem outline
    ]
    draw_row_map(img, 13, 14, coat_rows, coat_legend)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-scallop-bass-drum", (32, 32), draw_scallop_bass_drum()),
        ("fa-harbor-boat-hook-coat-tree", (32, 48), draw_boat_hook_coat_tree()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()