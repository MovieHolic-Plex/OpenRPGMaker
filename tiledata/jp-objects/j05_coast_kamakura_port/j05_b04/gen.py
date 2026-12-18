#!/usr/bin/env python3
"""
J05_B04 — Japanese Coastal & Kamakura Port Objects (j05_coast_kamakura_port)
Batch j05_b04: 테트라포드·방파제·등대·항로표지·바다 도리이 10종

1-Pass Carbon Medium pixel-art generator locked 100% to `fable-city.json`.
- Zero palette violations (pv=0)
- Binary alpha only (av=0, alpha in {0, 255})
- Zero pure black (#000000 = 0px)
- Zero baked-in people
- Center walk-through archway of `jp-j05-sea-shrine-torii` cleanly alpha=0 above water ripples
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Strict pixel-exact RGBA canvas with zero anti-aliasing and binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, min(x0, x1)), min(self.w - 1, max(x0, x1)) + 1):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, min(y0, y1)), min(self.h - 1, max(y0, y1)) + 1):
                self.px[x, y] = c

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx: int, cy: int, r: float, c: tuple[int, int, int, int]) -> None:
        ri = int(math.ceil(r))
        r2 = r * r
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                if dx * dx + dy * dy <= r2:
                    self.set(cx + dx, cy + dy, c)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.001, rx)
                ny = (y - cy) / max(0.001, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def save(self, filename: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / filename
        self.im.save(out, "PNG")
        return out


# ---------------------------------------------------------------------------
# Shared Coastal Concrete Tetrapod Sculptor (3/4 Tetrahedral 4-Pod Geometry)
# ---------------------------------------------------------------------------

def draw_tetrapod_34(
    cv: Canvas,
    cx: int,
    cy: int,
    *,
    ramp: list[tuple[int, int, int, int]],
    scale: float = 1.0,
    pose: str = "standard",
    algae_y: int | None = None,
    salt_specks: bool = True,
) -> None:
    """
    Sculpt a true 3/4 top-down 4-legged concrete wave-breaker tetrapod (消波ブロック)
    via exact 3D orthographic ray-casting against 4 smooth-blended truncated concrete cones.
    `ramp` is a 7-step concrete/ibushi/pavement ramp [0=darkest .. 6=brightest].
    """
    c0, c1, c2, c3, c4, c5, c6 = ramp[0], ramp[1], ramp[2], ramp[3], ramp[4], ramp[5], ramp[6]

    # 3D tetrahedral pod unit directions in (X=right, Y=toward viewer/down-screen, Z=up)
    # 4 pods: [0]=upright top arm, [1]=front-right leg, [2]=front-left leg, [3]=rear-left/right 4th leg
    if pose == "standard":
        raw_dirs = [
            (0.03, 0.12, 0.992),     # upright top pod (tilted slightly toward camera to show 3/4 disc)
            (0.81, 0.48, -0.33),     # front-right tripod leg
            (-0.80, 0.50, -0.33),    # front-left tripod leg
            (-0.52, -0.80, -0.28),   # rear-left 4th leg peeking out clearly behind left shoulder!
        ]
    elif pose == "tilted_left":
        raw_dirs = [
            (-0.18, 0.10, 0.978),    # top pod leaning slightly left
            (0.76, 0.54, -0.35),     # front-right leg
            (-0.84, 0.43, -0.32),    # front-left leg
            (0.48, -0.83, -0.28),    # rear-right 4th leg peeking out behind right shoulder!
        ]
    else:  # tilted_right
        raw_dirs = [
            (0.18, 0.10, 0.978),     # top pod leaning slightly right
            (0.84, 0.43, -0.32),     # front-right leg
            (-0.76, 0.54, -0.35),    # front-left leg
            (-0.48, -0.83, -0.28),   # rear-left 4th leg
        ]

    pods_dirs: list[tuple[float, float, float]] = []
    for dx0, dy0, dz0 in raw_dirs:
        dn = math.sqrt(dx0 * dx0 + dy0 * dy0 + dz0 * dz0)
        pods_dirs.append((dx0 / dn, dy0 / dn, dz0 / dn))

    arm_len = 12.2 * scale
    r_root = 4.65 * scale
    r_tip = 3.25 * scale
    k_smooth = 1.85 * scale

    def pod_frustum_sdf(px: float, py: float, pz: float, dx: float, dy: float, dz: float) -> float:
        # Signed distance to a truncated cone along (0,0,0) -> arm_len*(dx,dy,dz)
        proj = px * dx + py * dy + pz * dz
        rx = px - proj * dx
        ry = py - proj * dy
        rz = pz - proj * dz
        rho = math.sqrt(rx * rx + ry * ry + rz * rz)
        t = max(0.0, min(1.0, proj / arm_len))
        rad = r_root + (r_tip - r_root) * t
        d_side = rho - rad
        d_cap_top = proj - arm_len
        d_cap_bot = -proj - r_root * 0.6
        d_axial = max(d_cap_top, d_cap_bot)
        if d_side > 0.0 and d_axial > 0.0:
            return math.hypot(d_side, d_axial)
        return max(d_side, d_axial)

    def tetrapod_sdf(px: float, py: float, pz: float) -> float:
        # Smooth polynomial union of all 4 concrete frustum pods
        d = pod_frustum_sdf(px, py, pz, *pods_dirs[0])
        for i in range(1, 4):
            di = pod_frustum_sdf(px, py, pz, *pods_dirs[i])
            h = max(0.0, min(1.0, 0.5 + 0.5 * (di - d) / k_smooth))
            d = di * (1.0 - h) + d * h - k_smooth * h * (1.0 - h)
        return d

    # 3/4 Orthographic camera at 36 deg downward pitch
    sin_a = math.sin(math.radians(36.0))
    cos_a = math.cos(math.radians(36.0))
    # Top-left sun vector in 3D (X=-left, Y=+front-left, Z=+up)
    lx, ly, lz = -0.56, 0.30, 0.77
    ln = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ln, ly / ln, lz / ln

    bound = int(math.ceil(17.0 * scale))
    hit_depth: dict[tuple[int, int], float] = {}
    hit_shade: dict[tuple[int, int], int] = {}

    for sy_off in range(-bound, bound + 1):
        u = -float(sy_off)
        for sx_off in range(-bound, bound + 1):
            dx_s = float(sx_off)
            # Ray march t from -19 (near camera) to +19 (far)
            t = -19.0 * scale
            t_max = 19.0 * scale
            hit = False
            while t <= t_max:
                px = dx_s
                py = -u * sin_a - t * cos_a
                pz = u * cos_a - t * sin_a
                dist = tetrapod_sdf(px, py, pz)
                if dist <= 0.04:
                    hit = True
                    break
                t += max(0.32, dist * 0.85)
            if not hit:
                continue

            # Refine surface normal via finite differences
            eps = 0.25
            nx = tetrapod_sdf(px + eps, py, pz) - tetrapod_sdf(px - eps, py, pz)
            ny = tetrapod_sdf(px, py + eps, pz) - tetrapod_sdf(px, py - eps, pz)
            nz = tetrapod_sdf(px, py, pz + eps) - tetrapod_sdf(px, py, pz - eps)
            nn = max(1e-5, math.sqrt(nx * nx + ny * ny + nz * nz))
            nx, ny, nz = nx / nn, ny / nn, nz / nn

            ndotl = nx * lx + ny * ly + nz * lz
            # Ambient occlusion in deep central lower crotch & ground underside
            ao = 0.0
            if pz < -1.0 * scale and (px * px + py * py) < (5.0 * scale) ** 2:
                ao = -0.22

            lit = ndotl + 0.16 * nz + ao
            # Flat circular end-cap boost so the 3/4 top cap & front leg discs pop cleanly!
            is_top_cap = (
                px * pods_dirs[0][0] + py * pods_dirs[0][1] + pz * pods_dirs[0][2]
            ) > arm_len - 0.55
            if is_top_cap:
                idx = 6 if nx * (-0.5) + ny * 0.5 > -0.2 else 5
            elif lit > 0.62:
                idx = 6
            elif lit > 0.30:
                idx = 5
            elif lit > -0.04:
                idx = 4
            elif lit > -0.36:
                idx = 3
            else:
                idx = 2

            qx, qy = cx + sx_off, cy + sy_off
            hit_depth[(qx, qy)] = t
            hit_shade[(qx, qy)] = idx

    # Apply crisp material-colored silhouette & depth-crease outline (NO internal muddy stamp rings!)
    for (qx, qy), idx in hit_shade.items():
        t_cur = hit_depth[(qx, qy)]
        is_sil = False
        is_crease = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (qx + ox, qy + oy)
            if nb not in hit_depth:
                is_sil = True
                break
            if hit_depth[nb] - t_cur > 3.4 * scale:
                is_crease = True

        if is_sil:
            # Sunlit upper-left silhouette uses mid-dark concrete c2/c1; shaded lower-right uses c0/c1
            upper_left = ((qx - 1, qy) not in hit_depth or (qx, qy - 1) not in hit_depth) and (
                (qx + 1, qy) in hit_depth and (qx, qy + 1) in hit_depth
            )
            cv.set(qx, qy, c2 if upper_left else c0)
        elif is_crease:
            cv.set(qx, qy, c1 if idx <= 3 else c2)
        else:
            cv.set(qx, qy, ramp[idx])

    # Subtle steel-mold seam line down front of upright pod
    tx_top = int(round(cx + pods_dirs[0][0] * arm_len * 0.4))
    cv.set(tx_top, int(round(cy - arm_len * 0.72)), c4)

    # Optional dark tidal algae line & wet high-tide stain along lower legs
    if algae_y is not None:
        ms = R["moss"]
        fo = R["foliage"]
        for (qx, qy), idx in hit_shade.items():
            if qy >= algae_y:
                dy_a = qy - algae_y
                wave = ((qx * 5 + qy * 3) % 3) - 1
                cur = cv.get(qx, qy)
                if cur == c0:
                    continue
                if dy_a + wave >= 2:
                    cv.set(qx, qy, ms[0] if idx <= 3 else fo[1])
                elif dy_a + wave >= 0:
                    cv.set(qx, qy, ms[2] if idx >= 5 else ms[1])

    # Sea-salt mineral crust speckles on sun-baked concrete shoulders
    if salt_specks:
        wh6 = R["white"][6]
        cw5 = R["coolwhite"][5]
        for sx, sy in (
            (cx - 2, cy - 3),
            (cx + 2, cy - 4),
            (cx - 5, cy + 3),
            (cx + 5, cy + 3),
        ):
            if (sx, sy) in hit_shade and hit_shade[(sx, sy)] >= 4:
                cv.set(sx, sy, wh6 if (sx + sy) % 2 == 0 else cw5)


# ---------------------------------------------------------------------------
# 1. jp-j05-tetrapod-single (32x32, 2x2, Class C)
# ---------------------------------------------------------------------------

def gen_tetrapod_single() -> Path:
    """Iconic Japanese coastal concrete four-legged tetrapod weathered with sea salt and tidal algae line."""
    cv = Canvas(32, 32)
    co = R["concrete"]
    pv = R["pavement"]
    ku = R["kuro"]
    ms = R["moss"]

    # Ground/rock contact shadow beneath the 3 resting base pods (binary alpha=255!)
    cv.ellipse(8, 22, 5.0, 2.2, pv[0])
    cv.ellipse(10, 27, 5.8, 2.4, ku[0])
    cv.ellipse(24, 26, 6.0, 2.5, ku[0])
    cv.rect(9, 24, 24, 27, pv[0])
    cv.hline(11, 25, 28, ku[0])

    # Draw main 32x32 concrete tetrapod (hub at 15, 16) with dark tidal algae belt below y=23
    draw_tetrapod_34(cv, 15, 16, ramp=co, scale=1.0, pose="standard", algae_y=23, salt_specks=True)

    # Extra crisp white sea-salt tide-line crust & barnacle specks just above the green-dark algae belt
    for sx, sy in ((7, 22), (9, 23), (11, 22), (20, 22), (22, 23), (25, 22), (14, 20), (17, 21)):
        if cv.get(sx, sy)[3] == 255:
            cv.set(sx, sy, R["cream"][5] if sx % 2 == 0 else R["white"][5])

    # Tiny wet green seaweed wisps clinging to foot base
    for mx, my in ((6, 25), (12, 27), (21, 26), (27, 25)):
        cv.set(mx, my, ms[1])

    return cv.save("jp-j05-tetrapod-single.png")


# ---------------------------------------------------------------------------
# 2. jp-j05-tetrapod-cluster (64x32, 4x2, Class C)
# ---------------------------------------------------------------------------

def gen_tetrapod_cluster() -> Path:
    """Interlocking cluster of three weathered grey Japanese coastal tetrapods splashed with white ocean foam."""
    cv = Canvas(64, 32)
    co = R["concrete"]
    ib = R["ibushi"][:7]
    pv = R["pavement"]
    bl = R["blue"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    ku = R["kuro"]

    # Churning coastal turquoise-blue wave surge apron along bottom (y=21..30)
    cv.rect(4, 23, 59, 29, bl[1])
    cv.ellipse(15, 26, 13, 4.2, tl[1])
    cv.ellipse(33, 27, 15, 4.0, bl[2])
    cv.ellipse(49, 26, 13, 4.2, tl[2])
    # Deep shadow pockets in wave crevices between interlocking pods
    cv.rect(18, 18, 45, 25, ku[0])

    # 1) Rear-Center Elevated Interlocking Tetrapod (cx=31, cy=13, bright sun-bleached concrete)
    draw_tetrapod_34(cv, 31, 13, ramp=co, scale=0.88, pose="standard", algae_y=22, salt_specks=True)

    # 2) Left Foreground Tetrapod (cx=14, cy=16, darker salt-wet ibushi grey concrete, tilted left)
    draw_tetrapod_34(cv, 14, 16, ramp=ib, scale=0.92, pose="tilted_left", algae_y=23, salt_specks=True)

    # 3) Right Foreground Tetrapod (cx=48, cy=16, weathered harbour pavement-grey concrete, tilted right)
    draw_tetrapod_34(cv, 48, 16, ramp=pv, scale=0.94, pose="tilted_right", algae_y=23, salt_specks=True)

    # Re-carve deep cavern crevice shadows where the 3 tetrapods interlock tightly
    for sx, sy in (
        (22, 19), (23, 19), (23, 20), (24, 20), (22, 21),
        (38, 19), (39, 19), (39, 20), (40, 20), (38, 21),
        (30, 21), (31, 21), (32, 21),
    ):
        cv.set(sx, sy, ku[0])

    # Dynamic Crisp White Ocean Foam Collars, Turquoise Wave Wash & Upward Splash Spray!
    # Turquoise translucent-feeling (opaque pixel palette!) surge tongues lapping up pods
    for x in range(3, 61):
        y_base = 28 + ((x * 7) % 3) - 1
        cv.set(x, y_base, tl[3] if x % 3 != 0 else gl[4])
        if 5 <= x <= 58:
            cv.set(x, y_base - 1, gl[5] if (x % 4 in (0, 1)) else tl[4])

    # Frothy white foam lace hugging base of all three tetrapods (y=24..30)
    foam_runs = [
        (3, 12, 27), (6, 18, 28), (11, 24, 26), (17, 29, 28),
        (23, 37, 25), (26, 42, 27), (34, 48, 26), (41, 56, 28), (47, 60, 27),
        (8, 15, 29), (28, 39, 29), (45, 55, 29),
    ]
    for x0, x1, fy in foam_runs:
        for fx in range(x0, x1 + 1):
            if (fx + fy) % 5 != 0:
                cv.set(fx, fy, wh[6] if (fx + fy) % 2 == 0 else cw[5])

    # Dramatic breaking wave splash bursting upward in the right-center gap (x=35..45, y=11..25)!
    splash_core = [
        (37, 24), (38, 24), (39, 24), (40, 24), (41, 24),
        (37, 23), (38, 23), (39, 23), (40, 23),
        (38, 22), (39, 22), (40, 22), (41, 22),
        (38, 21), (39, 21), (37, 20), (38, 20),
        (39, 19), (40, 18), (38, 17), (39, 16),
        # Left secondary splash tongue (x=21..25, y=18..25)
        (22, 25), (23, 25), (24, 25), (23, 24), (24, 24),
        (23, 23), (22, 22), (23, 21), (24, 19),
    ]
    for sx, sy in splash_core:
        cv.set(sx, sy, wh[6])
        if cv.get(sx + 1, sy)[3] == 255:
            cv.set(sx + 1, sy, gl[6])

    # Airborne crisp 1px ocean spray droplets above the splash!
    for dx, dy, col in (
        (37, 14, wh[6]), (41, 15, gl[6]), (39, 12, wh[6]), (43, 13, cw[5]),
        (35, 16, gl[5]), (22, 17, wh[6]), (25, 16, gl[6]), (56, 21, wh[6]),
        (58, 19, cw[5]), (5, 22, wh[6]), (3, 20, gl[6]),
    ):
        cv.set(dx, dy, col)

    return cv.save("jp-j05-tetrapod-cluster.png")


# ---------------------------------------------------------------------------
# 3. jp-j05-tetrapod-mossy (48x32, 3x2, Class C)
# ---------------------------------------------------------------------------

def gen_tetrapod_mossy() -> Path:
    """Ancient tidal-zone pair of concrete tetrapods encrusted with green sea-moss, barnacles & perched white seagull."""
    cv = Canvas(48, 32)
    st_stone = R["stone"]
    fl = R["flagstone"]
    ms = R["moss"]
    fo = R["foliage"]
    lw = R["lawn"]
    cr = R["cream"]
    wh = R["white"]
    cw = R["coolwhite"]
    ku = R["kuro"]
    tl = R["teal"]

    # Build a 7-step ancient weathered warm-stone concrete ramp from flagstone + stone
    ancient_ramp = [st_stone[0], fl[1], fl[2], fl[3], fl[4], fl[5], st_stone[6]]

    # Shallow tidal rock-pool & wet dark seaweed bed at base (y=23..30)
    cv.ellipse(16, 27, 13, 3.5, tl[0])
    cv.ellipse(34, 27, 11, 3.5, ku[0])
    cv.rect(8, 25, 41, 29, ms[0])
    # Shimmering trapped tide-pool water highlights
    cv.hline(21, 27, 28, tl[2])
    cv.hline(22, 25, 29, R["glass"][4])

    # 1) Right Older Settled/Sunken Tetrapod (cx=34, cy=18, scale=0.86, tilted right)
    draw_tetrapod_34(cv, 34, 18, ramp=ancient_ramp, scale=0.86, pose="tilted_right", algae_y=21, salt_specks=False)

    # 2) Left Larger Ancient Tetrapod (cx=15, cy=17, scale=0.95, standard upright)
    draw_tetrapod_34(cv, 15, 17, ramp=R["concrete"], scale=0.95, pose="standard", algae_y=22, salt_specks=False)

    # Deep crevice shadow between the pair
    for sx, sy in ((24, 20), (25, 21), (25, 22), (24, 23), (26, 23)):
        cv.set(sx, sy, ku[0])

    # Thick Lush Green Sea-Moss (アオサ / Aosa) Draping Mid Concrete Shoulders & Tidal Belts
    # (leaving both concrete top caps partially exposed so the 4-pod concrete geometry reads clearly!)
    moss_patches = [
        # Left tetrapod mid-hub saddle & lower knees
        (11, 16, 2), (14, 18, 3), (18, 18, 2), (9, 20, 2), (20, 21, 2),
        # Right tetrapod mossy hub saddle & tidal knees (top cap stays visible at y=9..12!)
        (33, 16, 3), (36, 17, 3), (29, 21, 2), (39, 21, 3),
    ]
    for mx, my, mr in moss_patches:
        for dy in range(-mr, mr + 1):
            for dx in range(-mr, mr + 1):
                if dx * dx + dy * dy <= mr * mr + ((dx + dy) % 2):
                    px, py = mx + dx, my + dy
                    cur = cv.get(px, py)
                    if cur[3] == 255 and cur not in (ku[0], st_stone[0], R["concrete"][0]):
                        lit = -dx - dy
                        tone = lw[4] if lit >= 2 else (fo[4] if lit >= 0 else (ms[2] if lit >= -2 else fo[2]))
                        cv.set(px, py, tone)
    # Small moss tuft accent on edge of right tetrapod's top cap
    cv.set(34, 11, ms[3])
    cv.set(35, 11, fo[3])
    # Hanging moss tendrils dripping down concrete faces
    for tx, ty0, ty1 in ((12, 18, 22), (18, 19, 23), (32, 18, 23), (35, 19, 24), (39, 21, 25)):
        for ty in range(ty0, ty1 + 1):
            if cv.get(tx, ty)[3] == 255:
                cv.set(tx, ty, fo[3] if ty == ty0 else ms[2])

    # Pale Calcareous Barnacle Clusters (フジツボ) stippled along tidal band (y=19..26)
    barnacles = [
        (7, 22), (8, 23), (9, 21), (19, 23), (21, 22), (22, 24),
        (28, 22), (29, 23), (37, 24), (41, 23), (42, 24), (15, 21), (33, 22),
    ]
    for bx, by in barnacles:
        if cv.get(bx, by)[3] == 255:
            cv.set(bx, by, cr[5])
            if cv.get(bx + 1, by)[3] == 255:
                cv.set(bx + 1, by, st_stone[3])

    # Perched Crisp White Japanese Seagull (ウミネコ) standing atop Left Tetrapod's Top Pod Cap (y=7..9)!
    # Tiny orange webbed feet + shadow on concrete cap (x=14..16, y=7..8)
    cv.set(15, 7, R["orange"][3])
    cv.set(17, 7, R["orange"][3])
    cv.set(16, 8, R["concrete"][3])
    # Plump white breast & belly (x=14..18, y=4..6) facing LEFT-front
    cv.rect(14, 4, 18, 6, wh[6])
    cv.hline(15, 18, 6, cw[4])
    # Slate-grey folded wing mantle & black-tipped tail extending right (x=16..21, y=4..6)
    cv.rect(16, 4, 19, 5, R["kawara"][5])
    cv.hline(17, 20, 5, R["steel"][3])
    cv.set(20, 5, ku[1])   # iconic black tail tip of Japanese umineko gull!
    cv.set(21, 5, wh[6])
    # Crisp round white head (x=13..15, y=2..4), dark bead eye, & yellow beak pointing left!
    cv.rect(13, 2, 15, 4, wh[6])
    cv.set(13, 3, ku[1])   # eye
    cv.set(11, 3, R["yellow"][4])  # yellow beak tip
    cv.set(12, 3, R["yellow"][5])  # yellow beak base

    return cv.save("jp-j05-tetrapod-mossy.png")


# ---------------------------------------------------------------------------
# Shared Breakwater Lighthouse Sculptor Helper + 3 Distinct Harbor Variants
# ---------------------------------------------------------------------------

def draw_cyl_band(
    cv: Canvas,
    yc: int,
    x_left: float,
    x_right: float,
    tones: list[tuple[int, int, int, int]],
) -> None:
    """
    Paint one horizontal scanline of a 3/4 cylindrical tower from x_left..x_right
    using 6 tones: [left_edge, highlight, lit_mid, core_mid, right_shade, right_edge].
    """
    xl = int(round(x_left))
    xr = int(round(x_right))
    w = max(1, xr - xl)
    for x in range(xl, xr + 1):
        if x == xl:
            cv.set(x, yc, tones[0])
        elif x == xr:
            cv.set(x, yc, tones[5])
        else:
            t = (x - xl) / w
            if t < 0.28:
                cv.set(x, yc, tones[1])
            elif t < 0.52:
                cv.set(x, yc, tones[2])
            elif t < 0.78:
                cv.set(x, yc, tones[3])
            else:
                cv.set(x, yc, tones[4])


# ---------------------------------------------------------------------------
# 4. jp-j05-lighthouse-white (32x64, 2x4, Class C)
# ---------------------------------------------------------------------------

def gen_lighthouse_white() -> Path:
    """Iconic Japanese fishing-port white concrete breakwater lighthouse (白灯台) with green dome & steel door."""
    cv = Canvas(32, 64)
    wh = R["white"]
    cw = R["coolwhite"]
    co = R["concrete"]
    st = R["steel"]
    gl = R["glass"]
    md = R["midori"]
    tl = R["teal"]
    ku = R["kuro"]

    # --- 1) Ground Contact Shadow & Stepped Breakwater Pedestal Base (y=49..62) ---
    cv.ellipse(16, 59, 13.5, 3.6, ku[0])
    cv.rect(4, 58, 28, 61, R["asphalt"][0])
    cv.hline(6, 27, 62, ku[0])

    # Vertical circular/octagonal concrete pedestal wall (y=52..60, x=4..27)
    base_tones = [co[1], co[5], co[4], co[3], co[2], co[0]]
    for y in range(52, 60):
        draw_cyl_band(cv, y, 4, 27, base_tones)
    # Wet sea-spray damp band & tiny moss dots along bottom rim (y=58..60)
    draw_cyl_band(cv, 59, 4, 27, [co[0], co[3], co[2], co[1], co[0], ku[0]])
    draw_cyl_band(cv, 60, 5, 26, [ku[0], co[2], co[1], co[1], ku[0], ku[0]])
    for mx in (7, 8, 22, 24):
        cv.set(mx, 59, R["moss"][1])

    # 3/4 Elliptical Pedestal Top Deck Shelf (y=48..53, x=4..27) — clear walkable 3/4 surface!
    cv.ellipse(15.5, 51.0, 11.8, 3.2, co[0])
    cv.ellipse(15.5, 50.8, 11.0, 2.6, co[5])
    cv.ellipse(15.0, 50.5, 9.5, 2.0, co[6])
    cv.hline(6, 25, 53, co[3])  # front chamfer edge

    # --- 2) Tapered Cylindrical White Concrete Lighthouse Shaft (y=19..51) ---
    # Tapers cleanly from width 19px (x=6..25) at y=51 to width 15px (x=8..23) at y=20
    white_tones = [cw[1], wh[6], wh[5], cw[4], cw[2], cw[0]]
    seam_tones = [cw[0], cw[4], cw[3], cw[2], cw[1], cw[0]]
    for y in range(20, 52):
        t = (y - 20) / 31.0  # 0 at top -> 1 at bottom
        half_w = 7.4 + 2.1 * t
        tones = seam_tones if y in (28, 37, 45) else white_tones
        draw_cyl_band(cv, y, 15.5 - half_w, 15.5 + half_w, tones)

    # Tower base collar shadow on pedestal top
    cv.hline(8, 23, 51, cw[2])
    cv.hline(9, 22, 52, co[3])

    # Two Recessed Stairwell Slit Windows (y=24..27 and y=32..35)
    for wy in (24, 32):
        cv.rect(14, wy, 17, wy + 3, cw[1])
        cv.rect(15, wy + 1, 16, wy + 2, gl[1])
        cv.set(15, wy + 1, gl[4])
        cv.hline(14, 17, wy + 4, wh[6])  # bright sunlit concrete sill

    # Japanese Coast Guard Blue/White Identification Plaque above door (y=39..41)
    cv.rect(14, 39, 17, 41, R["blue"][2])
    cv.hline(15, 16, 40, wh[6])

    # --- 3) Recessed Heavy Marine Steel Service Door & Entry Steps (x=12..19, y=43..61) ---
    # Deep concrete doorframe reveal
    cv.rect(12, 43, 19, 51, cw[1])
    cv.vline(19, 43, 51, wh[5])  # lit right inner reveal from top-left light!
    # Marine grey-blue painted steel door leaf (x=13..18, y=44..51)
    cv.rect(13, 44, 18, 51, st[3])
    cv.vline(13, 44, 51, st[4])
    cv.vline(18, 44, 51, st[1])
    # Round brass-rimmed door porthole + dogging handle
    cv.rect(15, 45, 16, 46, gl[2])
    cv.set(15, 45, gl[5])
    cv.set(17, 48, R["yellow"][4])  # brass lever latch
    # Two projecting concrete front entry steps (x=11..20, y=52..61)
    cv.rect(12, 52, 19, 54, co[6])   # upper step top
    cv.hline(12, 19, 55, co[3])      # upper riser
    cv.rect(11, 56, 20, 58, co[5])   # lower step top
    cv.hline(11, 20, 59, co[2])      # lower riser
    cv.hline(11, 20, 60, co[0])

    # --- 4) Flared Gallery Corbel, 3/4 Elliptical Walkway Deck & Open Iron Railing (y=12..21) ---
    # Dark underside eave shadow under cantilevered gallery slab
    draw_cyl_band(cv, 20, 7, 24, [cw[0], cw[2], cw[1], cw[1], cw[0], ku[0]])
    draw_cyl_band(cv, 19, 6, 25, [cw[0], cw[3], cw[2], cw[1], cw[0], ku[0]])
    # 3/4 Gallery concrete slab rim & visible top deck (x=4..27, y=15..18)
    cv.ellipse(15.5, 17.2, 11.5, 2.5, cw[1])
    cv.ellipse(15.5, 16.6, 11.2, 2.2, wh[5])
    cv.ellipse(15.5, 16.3, 10.2, 1.8, co[5])  # walkable grey deck floor

    # --- 5) Cylindrical Glass Lantern Room & Fresnel Lens (x=10..21, y=7..16) ---
    # White lantern parapet base (y=14..16)
    for y in range(14, 17):
        draw_cyl_band(cv, y, 10, 21, white_tones)
    # Curved aqua-blue glass panes (y=8..13, x=10..21)
    glass_tones = [st[1], gl[5], gl[4], gl[3], gl[2], st[0]]
    for y in range(8, 14):
        draw_cyl_band(cv, y, 10, 21, glass_tones)
    # Crystalline Fresnel prism beacon lens gleaming inside center (x=13..18, y=9..12)
    cv.rect(14, 9, 17, 12, gl[6])
    cv.rect(15, 10, 16, 11, wh[6])
    cv.set(14, 10, R["yellow"][5])  # subtle prism sparkle
    # Vertical dark steel lantern mullions
    for mx in (10, 13, 18, 21):
        cv.vline(mx, 8, 13, st[1] if mx < 18 else st[0])

    # Foreground Open Steel Gallery Railing curving in front of lantern base (y=12..17)!
    # Back rail posts at outer edges
    cv.vline(5, 12, 16, st[3])
    cv.vline(26, 12, 16, st[1])
    # Curved 3/4 front top handrail (y=12 at sides -> y=13..14 across front)
    for rx in range(5, 27):
        ry = 12 if rx in (5, 6, 25, 26) else (13 if rx in (7, 8, 23, 24) else 14)
        cv.set(rx, ry, st[5] if rx < 16 else st[3])
        # Mid-rail 1px lower on sides, open balusters down to deck!
        if rx in (5, 8, 12, 15, 19, 23, 26):
            cv.vline(rx, ry + 1, ry + 3, st[2] if rx < 17 else st[1])

    # --- 6) Iconic Verdigris-Green Copper Dome Roof & Lightning Finial (y=1..8) ---
    # Eave overhang lip at y=8 (x=9..22)
    cv.hline(9, 22, 8, md[1])
    cv.hline(10, 16, 8, md[3])
    # Sculpted rounded dome (y=4..7)
    dome_spans = [(7, 10, 21), (6, 10, 21), (5, 11, 20), (4, 13, 18)]
    dome_tones = [md[1], tl[5], md[5], md[4], md[2], md[0]]
    for dy, xl, xr in dome_spans:
        draw_cyl_band(cv, dy, xl, xr, dome_tones)
    cv.set(13, 5, R["green"][5])  # specular copper-patina dome highlight
    cv.set(14, 5, tl[5])
    # Ventilator ball & lightning finial rod (y=1..3)
    cv.rect(15, 3, 16, 3, md[4])
    cv.vline(15, 1, 2, st[5])
    cv.set(16, 2, st[3])  # tiny wind vane spur

    return cv.save("jp-j05-lighthouse-white.png")


# ---------------------------------------------------------------------------
# 5. jp-j05-lighthouse-red (32x64, 2x4, Class C)
# ---------------------------------------------------------------------------

def gen_lighthouse_red() -> Path:
    """Matching Japanese harbor entrance crimson-red breakwater lighthouse (赤灯台) with glowing warm beacon."""
    cv = Canvas(32, 64)
    rd = R["red"]
    mp = R["maple"]
    orng = R["orange"]
    yl = R["yellow"]
    co = R["concrete"]
    st = R["steel"]
    wh = R["white"]
    ku = R["kuro"]

    # --- 1) Ground Shadow & Heavy Harbor Granite/Concrete Caisson Base (y=49..62) ---
    cv.ellipse(16, 59, 13.5, 3.6, ku[0])
    cv.rect(4, 58, 28, 61, R["asphalt"][0])
    cv.hline(6, 27, 62, ku[0])

    # Circular grey concrete breakwater caisson base (y=53..60) + red painted upper plinth ring (y=51..52)
    stone_tones = [co[0], co[4], co[3], co[2], co[1], ku[0]]
    for y in range(53, 61):
        draw_cyl_band(cv, y, 4, 27, stone_tones)
    # 3/4 Elliptical Red-Trimmed Pedestal Top Deck (y=48..53)
    cv.ellipse(15.5, 51.2, 11.8, 3.0, mp[0])
    cv.ellipse(15.5, 50.8, 11.0, 2.5, rd[3])
    cv.ellipse(15.2, 50.4, 9.8, 2.0, rd[4])
    cv.hline(6, 25, 53, mp[2])

    # --- 2) Tapered Crimson-Red Steel/Concrete Tower Shaft (y=19..51) ---
    red_tones = [mp[1], rd[4], rd[3], mp[3], rd[1], rd[0]]
    flange_tones = [rd[0], rd[5], rd[4], rd[2], mp[1], rd[0]]
    for y in range(20, 52):
        t = (y - 20) / 31.0
        half_w = 7.3 + 2.2 * t
        tones = flange_tones if y in (27, 35, 43) else red_tones
        draw_cyl_band(cv, y, 15.5 - half_w, 15.5 + half_w, tones)

    # Subtle dried sea-salt spray flecks near lower crimson shaft
    for sx, sy in ((9, 47), (10, 49), (20, 48), (22, 46)):
        cv.set(sx, sy, R["kinari"][3])

    # Round Brass-Rimmed Porthole Window (y=29..32)
    cv.rect(14, 29, 17, 32, rd[0])
    cv.rect(15, 30, 16, 31, R["glass"][2])
    cv.set(15, 30, R["glass"][5])
    cv.hline(15, 16, 29, yl[3])  # brass rim top

    # Iconic Vertical White Japanese Coast Guard Nameplate (`海上保安庁` style) at y=35..41
    cv.box(13, 35, 17, 41, rd[0], wh[6])
    cv.vline(17, 35, 41, R["coolwhite"][3])
    cv.set(15, 37, ku[2])
    cv.set(15, 39, ku[2])

    # Heavy Bolted Crimson/Steel Service Door & White-Nosed Safety Steps (y=43..61)
    cv.rect(12, 43, 19, 51, rd[0])
    cv.vline(19, 43, 51, rd[4])  # lit right reveal
    cv.rect(13, 44, 18, 51, rd[2])
    cv.vline(13, 44, 51, rd[3])
    cv.box(14, 45, 17, 50, mp[1], rd[2])
    cv.set(17, 47, yl[4])  # brass wheel dog latch

    # Steps with crisp white painted safety step nosing
    cv.rect(12, 52, 19, 54, co[5])
    cv.hline(12, 19, 54, wh[6])
    cv.hline(12, 19, 55, co[2])
    cv.rect(11, 56, 20, 58, co[4])
    cv.hline(11, 20, 58, wh[5])
    cv.hline(11, 20, 59, co[1])

    # --- 3) Cantilevered Crimson Gallery Platform & Forged Dark-Iron Railing (y=12..21) ---
    draw_cyl_band(cv, 20, 7, 24, [rd[0], mp[2], rd[1], mp[1], rd[0], ku[0]])
    draw_cyl_band(cv, 19, 6, 25, [rd[0], rd[2], mp[2], rd[1], rd[0], ku[0]])
    cv.ellipse(15.5, 17.2, 11.8, 2.5, rd[0])
    cv.ellipse(15.5, 16.6, 11.3, 2.2, rd[4])
    cv.ellipse(15.5, 16.3, 10.2, 1.8, st[2])  # dark iron deck plate

    # --- 4) Radiant Glowing Warm Beacon Lamp Room (x=10..21, y=7..16) ---
    # Red lantern base collar (y=14..16)
    for y in range(14, 17):
        draw_cyl_band(cv, y, 10, 21, red_tones)

    # Warm illuminated lantern room panes: deep amber edges -> glowing golden-yellow Fresnel beacon core!
    warm_glass_tones = [ku[1], orng[4], yl[4], orng[4], orng[2], ku[0]]
    for y in range(8, 14):
        draw_cyl_band(cv, y, 10, 21, warm_glass_tones)
    # Brilliant warm beacon heart (x=13..18, y=9..12)
    cv.rect(13, 9, 18, 12, yl[4])
    cv.rect(14, 9, 17, 12, yl[5])
    cv.rect(15, 10, 16, 11, wh[6])  # incandescent filament center!
    # Dark iron diagonal/vertical astragal bars across glowing lantern glass
    for mx in (10, 13, 18, 21):
        cv.vline(mx, 8, 13, ku[1])

    # Forged Black-Iron Gallery Railing + Modern Harbor Solar Panel Module on Left Rail!
    cv.vline(4, 11, 16, ku[2])
    cv.vline(27, 11, 16, ku[1])
    for rx in range(4, 28):
        ry = 11 if rx in (4, 5, 26, 27) else (12 if rx in (6, 7, 24, 25) else 13)
        # Warm golden beacon reflection glint along center handrail!
        rail_col = orng[4] if 13 <= rx <= 18 else (ku[3] if rx < 16 else ku[1])
        cv.set(rx, ry, rail_col)
        if rx in (4, 8, 11, 15, 19, 23, 27):
            cv.vline(rx, ry + 1, ry + 3, ku[2] if rx < 16 else ku[0])

    # Angled dark-blue solar panel mounted on left gallery rail (x=3..8, y=13..16) — authentic 赤灯台 detail!
    cv.box(3, 13, 8, 16, st[4], R["navy"][2])
    cv.hline(4, 7, 14, R["blue"][4])
    cv.set(4, 14, R["glass"][6])

    # --- 5) Crimson-Red Cupola Dome & Finial Spike (y=1..8) ---
    cv.hline(9, 22, 8, rd[0])
    cv.hline(10, 17, 8, rd[3])
    dome_spans = [(7, 10, 21), (6, 10, 21), (5, 11, 20), (4, 13, 18)]
    dome_tones = [mp[1], orng[4], rd[4], rd[3], rd[1], rd[0]]
    for dy, xl, xr in dome_spans:
        draw_cyl_band(cv, dy, xl, xr, dome_tones)
    cv.set(13, 5, orng[5])  # warm highlight on red dome
    cv.rect(15, 3, 16, 3, rd[3])
    cv.vline(15, 1, 2, st[4])

    return cv.save("jp-j05-lighthouse-red.png")


# ---------------------------------------------------------------------------
# 6. jp-j05-lighthouse-rust (32x64, 2x4, Class C)
# ---------------------------------------------------------------------------

def gen_lighthouse_rust() -> Path:
    """Atmospheric weathered peeling-white isolated cape lighthouse streaked with orange rust, dark unlit lens & wild cliff grass."""
    cv = Canvas(32, 64)
    kn = R["kinari"]
    cr = R["cream"]
    st_stone = R["stone"]
    fl = R["flagstone"]
    co = R["concrete"]
    st = R["steel"]
    gl = R["glass"]
    orng = R["orange"]
    ch = R["cha"]
    br = R["brick"]
    ms = R["moss"]
    fo = R["foliage"]
    sw = R["straw"]
    ku = R["kuro"]

    # --- 1) Craggy Cliff-Rock & Cracked Stone Foundation Base (y=48..62) ---
    cv.ellipse(16, 59, 14.0, 3.8, ku[0])
    cv.rect(3, 57, 29, 61, st_stone[0])
    # Rough coastal cliff boulders around base
    cv.ellipse(7, 58, 5.2, 2.8, fl[1])
    cv.ellipse(25, 58, 5.0, 2.8, st_stone[1])
    cv.hline(5, 28, 62, ku[0])

    base_tones = [st_stone[0], fl[4], fl[3], st_stone[2], fl[1], ku[0]]
    for y in range(52, 60):
        draw_cyl_band(cv, y, 5, 26, base_tones)
        # Masonry block mortar lines
        if y in (55, 58):
            cv.hline(6, 25, y, fl[1])
    for jx in (9, 15, 21):
        cv.vline(jx, 53, 58, fl[1])

    # 3/4 Cracked Weathered Plinth Top (y=48..52)
    cv.ellipse(15.5, 51.0, 11.2, 2.8, st_stone[0])
    cv.ellipse(15.5, 50.6, 10.5, 2.3, fl[4])
    cv.ellipse(14.8, 50.3, 8.8, 1.8, fl[5])

    # --- 2) Aged Peeling-White Shaft with Spalled Concrete & Orange Rust Streaks (y=19..51) ---
    aged_white = [st_stone[2], kn[5], cr[5], kn[3], st_stone[3], st_stone[1]]
    for y in range(20, 52):
        t = (y - 20) / 31.0
        half_w = 7.2 + 2.1 * t
        draw_cyl_band(cv, y, 15.5 - half_w, 15.5 + half_w, aged_white)

    # Peeling plaster / spalled grey concrete & exposed old brick patches!
    spall_patches = [
        (10, 24, 12, 27, co[3]),
        (18, 30, 21, 34, st_stone[2]),
        (9, 38, 11, 42, fl[3]),
        (19, 43, 22, 47, br[2]),
    ]
    for x0, y0, x1, y1, col in spall_patches:
        cv.rect(x0, y0, x1, y1, col)
        cv.hline(x0, x1, y1 + 1, kn[5])  # bright peeled paint lip below spall!
    # Exposed brick courses inside lower-right spall
    cv.set(20, 44, br[4])
    cv.set(21, 46, br[3])

    # Hairline diagonal structural crack down mid-tower
    for cx_i, cy_i in ((17, 25), (17, 26), (18, 27), (18, 28), (19, 29), (18, 35), (19, 36), (19, 37)):
        cv.set(cx_i, cy_i, st_stone[1])

    # Dramatic Vertical Orange-Brown Rust Streaks Bleeding from Iron Gallery & Window Sills!
    rust_drips = [
        (11, 20, 31),
        (12, 20, 26),
        (15, 28, 36),
        (20, 20, 33),
        (21, 20, 27),
        (13, 43, 50),
        (18, 42, 49),
    ]
    for rx, ry0, ry1 in rust_drips:
        for ry in range(ry0, ry1 + 1):
            frac = (ry - ry0) / max(1, ry1 - ry0)
            rcol = ch[2] if frac < 0.25 else (orng[2] if frac < 0.6 else (orng[3] if frac < 0.85 else cr[3]))
            cv.set(rx, ry, rcol)

    # Dark Narrow Slit Window with Rusted Sill (y=24..28)
    cv.rect(14, 24, 16, 27, ku[1])
    cv.vline(15, 25, 26, gl[0])
    cv.hline(14, 16, 28, orng[2])

    # Corroded Rusted Iron Door & Crumbling Steps (y=43..60)
    cv.rect(12, 43, 19, 51, st_stone[1])
    cv.rect(13, 44, 18, 51, ch[2])
    cv.vline(13, 44, 51, ch[4])
    cv.rect(14, 45, 17, 50, ch[1])
    # Orange rust streaks across door plate
    cv.vline(15, 46, 50, orng[2])
    cv.set(16, 48, orng[3])
    # Cracked stone steps
    cv.rect(12, 52, 18, 54, fl[4])
    cv.hline(12, 18, 55, fl[2])
    cv.rect(11, 56, 19, 58, fl[3])
    cv.set(15, 57, fl[1])  # missing chipped step stone!

    # --- 3) Corroded Rusted Iron Gallery & Broken Baluster Gap (y=12..21) ---
    draw_cyl_band(cv, 20, 7, 24, [st_stone[0], ch[3], orng[2], ch[2], ch[1], ku[0]])
    draw_cyl_band(cv, 19, 6, 25, [ch[1], orng[3], ch[3], ch[2], ch[1], ku[0]])
    cv.ellipse(15.5, 17.2, 11.4, 2.4, ch[1])
    cv.ellipse(15.5, 16.5, 10.8, 2.0, ch[3])
    cv.ellipse(15.5, 16.2, 9.8, 1.6, fl[2])

    # --- 4) Dark Unlit Lantern Room & Dead Cold Lens (x=10..21, y=7..16) ---
    for y in range(14, 17):
        draw_cyl_band(cv, y, 10, 21, [ch[1], kn[3], cr[3], st_stone[3], ch[2], st_stone[0]])
    # Dark unlit salt-fogged glass panes (NO warm glow!)
    dead_glass = [ku[1], gl[2], gl[1], gl[0], ku[1], ku[0]]
    for y in range(8, 14):
        draw_cyl_band(cv, y, 10, 21, dead_glass)
    # Unlit dull grey Fresnel lens silhouette inside dark glass
    cv.rect(14, 9, 17, 12, st[2])
    cv.rect(15, 10, 16, 11, st[3])
    cv.set(14, 9, gl[3])   # faint cold overcast sky reflection only
    for mx in (10, 13, 18, 21):
        cv.vline(mx, 8, 13, ch[1])

    # Corroded Rusted Gallery Railing (with a broken gap around x=20..22!)
    cv.vline(5, 12, 16, ch[2])
    cv.vline(26, 13, 16, ch[1])
    for rx in range(5, 27):
        if rx in (20, 21):
            continue  # rusted-away missing rail gap!
        ry = 12 if rx in (5, 6, 25, 26) else (13 if rx in (7, 8, 23, 24) else 14)
        cv.set(rx, ry, orng[2] if rx in (9, 10, 15) else ch[2])
        if rx in (5, 9, 13, 17, 24, 26):
            cv.vline(rx, ry + 1, ry + 3, ch[1])

    # --- 5) Mottled Rust-and-Verdigris Oxidized Dome & Crooked Weathervane (y=1..8) ---
    cv.hline(9, 22, 8, ch[1])
    dome_spans = [(7, 10, 21), (6, 10, 21), (5, 11, 20), (4, 13, 18)]
    rust_dome = [ch[1], R["midori"][4], ch[4], orng[2], ch[2], ch[0]]
    for dy, xl, xr in dome_spans:
        draw_cyl_band(cv, dy, xl, xr, rust_dome)
    cv.set(13, 6, R["midori"][3])
    cv.set(16, 5, orng[3])
    # Slightly bent/tilted rusted finial rod
    cv.set(15, 3, ch[3])
    cv.set(15, 2, ch[2])
    cv.set(16, 1, orng[2])
    cv.set(14, 2, ch[2])

    # --- 6) Wild Coastal Cliff Grass & Dried Sea-Sedge Tufts around Base (y=50..62) ---
    # Left lush green & golden straw sea-grass cluster (x=2..11, y=50..61)
    grass_blades_left = [
        (3, 60, 2, 54, fo[3]),
        (4, 60, 3, 52, ms[3]),
        (5, 60, 5, 51, fo[4]),
        (6, 61, 7, 53, sw[4]),
        (7, 61, 9, 55, ms[4]),
        (8, 61, 8, 56, fo[2]),
        (10, 61, 11, 57, sw[3]),
    ]
    # Right wind-blown cliff grass & sedge cluster (x=20..29, y=51..61)
    grass_blades_right = [
        (21, 61, 20, 56, ms[3]),
        (22, 61, 23, 53, fo[3]),
        (24, 61, 25, 51, sw[4]),
        (25, 60, 27, 53, fo[4]),
        (26, 60, 28, 55, ms[2]),
        (28, 60, 29, 56, sw[3]),
    ]
    for x0, y0, x1, y1, gcol in grass_blades_left + grass_blades_right:
        cv.line(x0, y0, x1, y1, gcol)
        cv.set(x0, y0, fo[1])  # dark root base

    return cv.save("jp-j05-lighthouse-rust.png")


# ---------------------------------------------------------------------------
# 7. jp-j05-buoy-red-beacon (32x32, 2x2, Class C)
# ---------------------------------------------------------------------------

def gen_buoy_red_beacon() -> Path:
    """Salt-streaked bright-red Japanese maritime navigation channel buoy bobbing with solar beacon & splash ring."""
    cv = Canvas(32, 32)
    rd = R["red"]
    mp = R["maple"]
    orng = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    ku = R["kuro"]

    # --- 1) Coastal Water Ripple Pad & Crisp White Bobbing Splash Ring (y=20..30) ---
    cv.ellipse(15.5, 25.5, 13.5, 4.2, bl[1])
    cv.ellipse(15.5, 25.5, 11.8, 3.5, tl[2])
    # Outer concentric ripple ring highlights
    for rx_i in range(4, 28):
        if rx_i % 2 == 0:
            cv.set(rx_i, 28 if 8 <= rx_i <= 23 else 26, gl[4])
    cv.hline(7, 24, 29, bl[3])
    cv.hline(10, 21, 30, gl[5])

    # Frothy white splash collar around buoy waterline (y=22..27)
    cv.ellipse(15.5, 24.8, 9.6, 2.7, gl[5])
    cv.ellipse(15.5, 24.6, 8.8, 2.3, wh[6])
    # Splash droplets kicking outward left & right
    for sx, sy, scol in (
        (4, 23, wh[6]), (5, 22, gl[6]), (26, 22, wh[6]), (27, 24, cw[5]), (9, 27, wh[6]), (22, 27, wh[6])
    ):
        cv.set(sx, sy, scol)

    # --- 2) 3/4 Cylindrical Bright-Red Steel Buoy Float Body (x=8..23, y=16..24) ---
    # Subtle tilt/bob feel + rich crimson cylindrical shading
    buoy_tones = [mp[1], rd[5], rd[4], rd[3], rd[1], rd[0]]
    for y in range(18, 25):
        draw_cyl_band(cv, y, 8, 23, buoy_tones)
    # Dark wet algae/waterline rim at y=24 + white splash overlap in front (y=25)
    draw_cyl_band(cv, 24, 8, 23, [mp[0], rd[2], mp[2], mp[1], rd[0], ku[0]])
    for fx in (9, 10, 12, 13, 15, 16, 18, 20, 21):
        cv.set(fx, 25, wh[6] if fx % 2 == 1 else gl[6])

    # 3/4 Elliptical Upper Float Deck (x=8..23, y=15..18)
    cv.ellipse(15.5, 17.2, 7.6, 2.2, rd[0])
    cv.ellipse(15.5, 16.8, 7.2, 1.8, rd[4])
    cv.ellipse(15.0, 16.6, 6.0, 1.4, rd[5])
    # Steel mooring eye-lug & inspection hatch on float deck
    cv.rect(10, 17, 11, 17, st[4])
    cv.rect(19, 17, 20, 17, st[3])

    # Dried white sea-salt streaks down red float barrel
    for sx, sy in ((11, 19), (11, 20), (14, 21), (18, 20), (18, 21), (20, 19)):
        cv.set(sx, sy, R["kinari"][4] if sx < 16 else R["kinari"][2])

    # --- 3) Tapered Red Steel Lattice Mast (y=7..17, open alpha=0 between struts!) ---
    # 4 corner steel angle-iron legs tapering from x=(11,20) at y=17 to x=(13,18) at y=7
    cv.line(11, 17, 13, 7, rd[4])   # front-left lit leg
    cv.line(12, 17, 14, 7, rd[3])
    cv.line(20, 17, 18, 7, rd[1])   # front-right shaded leg
    cv.line(19, 17, 17, 7, rd[2])
    # Crisscross lattice truss bars (leaving transparent holes at y=9..10 & y=14..15!)
    cv.hline(12, 19, 12, rd[3])
    cv.line(12, 16, 18, 12, rd[2])
    cv.line(19, 16, 13, 12, mp[2])
    cv.line(13, 12, 17, 8, rd[3])

    # Angled Solar Charging Panel & White Channel Number Plate on Mid-Mast (y=11..14)
    cv.box(10, 11, 14, 14, st[4], R["navy"][2])
    cv.set(11, 12, bl[4])
    cv.set(12, 12, gl[6])  # solar cell sheen
    # Crisp white "2" / starboard marker plate on right strut (x=17..19, y=12..14)
    cv.rect(17, 12, 19, 14, wh[6])
    cv.set(18, 13, rd[3])

    # --- 4) Top Gallery Ring & Glowing Solar Marine Beacon Lamp (y=2..7) ---
    # 3/4 Mini service ring platform (x=12..19, y=6..7)
    cv.hline(12, 19, 6, rd[4])
    cv.hline(12, 19, 7, rd[1])
    # Glowing red-amber LED marine beacon lantern (x=14..17, y=2..5)
    cv.rect(14, 3, 17, 5, orng[4])
    cv.rect(15, 3, 16, 4, yl[5])   # bright beacon core!
    cv.set(15, 3, wh[6])
    cv.hline(14, 17, 2, rd[3])     # red lantern cap
    cv.set(15, 1, st[4])           # bird-deterrent top spike

    return cv.save("jp-j05-buoy-red-beacon.png")


# ---------------------------------------------------------------------------
# 8. jp-j05-breakwater-wall (64x32, 4x2, Class A)
# ---------------------------------------------------------------------------

def draw_rubber_tire_fender(cv: Canvas, cx: int, cy: int) -> None:
    """
    Sculpt a heavy weathered black rubber harbor truck-tire fender (11x12) hung by iron chain,
    casting a drop shadow down-right onto the concrete quay wall.
    """
    ku = R["kuro"]
    asp = R["asphalt"]
    st = R["steel"]
    ch = R["cha"]
    co = R["concrete"]

    # Cast shadow of tire onto concrete quay wall (offset +2, +2)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d = math.hypot(dx, dy)
            if 2.3 <= d <= 5.3:
                sx, sy = cx + dx + 2, cy + dy + 1
                if 13 <= sy <= 28:
                    cv.set(sx, sy, co[0] if sy < 25 else R["moss"][0])

    # Sculpt thick rubber tire torus (outer r=5.2, inner hollow r=2.2 -> shows concrete behind!)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d = math.hypot(dx, dy)
            if 2.1 <= d <= 5.2:
                px, py = cx + dx, cy + dy
                lit = (-0.7 * dx - 0.7 * dy) / 5.2
                # Ribbed tire tread texture on outer rim
                is_tread_notch = d >= 4.3 and ((dx + dy) % 2 == 0)
                if d >= 4.5:
                    col = ku[0] if (lit < 0.1 or is_tread_notch) else ku[2]
                elif lit > 0.42:
                    col = st[3] if not is_tread_notch else ku[3]  # sun-bleached rubber highlight
                elif lit > 0.0:
                    col = asp[3]
                elif lit > -0.4:
                    col = ku[2]
                else:
                    col = ku[1]
                cv.set(px, py, col)

    # Inner tire wall 3/4 thickness lip (visible top inner curve of donut hole)
    cv.hline(cx - 1, cx + 1, cy - 1, ku[1])

    # Heavy Rusted Iron Suspension Chain & Mooring Ring Shackle at Top (y=11..cy-4)
    # Cast-iron wall mounting plate & mooring ring at y=12..14
    cv.rect(cx - 1, 12, cx + 1, 14, st[1])
    cv.set(cx, 12, st[4])
    # Chain links + rust bleed down to top of tire
    for ly in range(13, cy - 3):
        cv.set(cx, ly, ch[3] if ly % 2 == 0 else st[3])
        cv.set(cx + 1, ly, ku[0])


def gen_breakwater_wall() -> Path:
    """
    Classic Japanese harbor concrete breakwater quay wall (64x32, 4x2, Class A)
    with deep parallel 3/4 concrete deck, bullrail curb, iron mooring rings, recessed ladder & 3 rubber tire fenders.
    """
    cv = Canvas(64, 32)
    co = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    ku = R["kuro"]
    yl = R["yellow"]
    ch = R["cha"]
    ms = R["moss"]
    bl = R["blue"]
    tl = R["teal"]
    gl = R["glass"]

    # --- 1) Class A Parallel Rectangular 3/4 Top Concrete Quay Deck (y=1..10, 10px deep!) ---
    # Back edge bevel (y=1) + broad walkable precast concrete deck slab (y=2..8)
    cv.hline(0, 63, 1, co[3])
    cv.rect(0, 2, 63, 8, co[5])
    cv.hline(0, 63, 2, co[6])  # bright back-top highlight

    # Subtle weathered harbor concrete texture patches & expansion joints every 16px
    for bx in range(0, 64, 16):
        cv.rect(bx + 3, 4, bx + 11, 6, pv[5])
        cv.set(bx + 6, 3, co[6])
        cv.set(bx + 13, 6, co[4])
    for jx in (15, 31, 47):
        cv.vline(jx, 1, 10, co[2])
        cv.vline(jx + 1, 2, 8, co[6])

    # Recessed Cast-Iron Deck Mooring Ring Plates bolted into top concrete deck (x=5..8 and x=55..58, y=3..6)
    for rx0 in (5, 36, 54):
        cv.rect(rx0, 3, rx0 + 4, 6, co[3])
        cv.rect(rx0 + 1, 4, rx0 + 3, 5, st[1])
        cv.set(rx0 + 1, 4, st[4])     # iron anchor plate sheen
        cv.set(rx0 + 2, 5, ku[2])     # heavy iron ring loop lying on deck
        cv.set(rx0 + 3, 5, st[5])

    # Raised 3/4 Harbor Bullrail Wheel-Stop Curb along Front Edge of Quay (y=8..11)
    # With two drainage scupper gaps at x=19..21 and x=43..45!
    for seg_x0, seg_x1 in ((0, 18), (22, 42), (46, 63)):
        cv.hline(seg_x0, seg_x1, 8, co[2])   # shadow behind curb on deck
        cv.hline(seg_x0, seg_x1, 9, co[6])   # 2px curb top face (y=9..10)
        cv.hline(seg_x0, seg_x1, 10, co[5])
        # Weathered yellow/black harbor edge caution markings on outer bullrail segments!
        for mx in range(seg_x0 + 1, seg_x1, 4):
            cv.hline(mx, min(seg_x1, mx + 1), 10, yl[4])
            if mx + 2 <= seg_x1:
                cv.hline(mx + 2, min(seg_x1, mx + 3), 10, ku[2])
        cv.hline(seg_x0, seg_x1, 11, co[3])  # 1px front curb nose

    # Scupper openings show flat concrete deck lip at y=9..11
    for gx in (19, 20, 21, 43, 44, 45):
        cv.set(gx, 9, co[4])
        cv.set(gx, 10, co[6])
        cv.set(gx, 11, co[4])

    # --- 2) Underside Coping Eave Shadow (y=12) & Vertical Concrete Quay Wall (y=13..28) ---
    cv.hline(0, 63, 12, co[1])  # crisp 1px overhang shadow under quay coping!

    for y in range(13, 29):
        base_col = co[4] if y < 17 else (co[3] if y < 23 else pv[2])
        cv.hline(0, 63, y, base_col)

    # Vertical concrete panel joints & form-tie dimples across front face
    for jx in (15, 31, 47):
        cv.vline(jx, 12, 28, co[1])
        cv.vline(jx + 1, 13, 24, co[4])
    for tx in (4, 27, 36, 59):
        for ty in (16, 22):
            cv.set(tx, ty, co[2])
            cv.set(tx, ty + 1, co[4])

    # Wet High-Tide Stain & Dark Green Sea-Algae Belt along Lower Wall (y=25..29)
    for x in range(64):
        wy = 25 + ((x * 5) % 2)
        cv.set(x, wy, ms[2] if x % 3 == 0 else pv[1])
        for ay in range(wy + 1, 30):
            cv.set(x, ay, ms[0] if (x + ay) % 2 == 0 else R["foliage"][1])
    # Pale barnacle line at y=25..26
    for bx in (2, 7, 17, 26, 38, 46, 58, 61):
        cv.set(bx, 25, R["cream"][4])

    # Harbor Waterline Lap & Deep Contact Shadow at Bottom (y=30..31)
    cv.hline(0, 63, 30, bl[1])
    cv.hline(0, 63, 31, R["navy"][0])
    for wx in (3, 4, 13, 14, 28, 29, 30, 44, 45, 56, 57):
        cv.set(wx, 30, gl[5] if wx % 2 == 0 else tl[3])

    # --- 3) Recessed Steel Harbor Rescue Ladder Niche (x=20..23, y=12..29) ---
    cv.rect(20, 12, 23, 29, ku[1])
    cv.vline(23, 12, 28, co[2])
    for rung_y in (14, 17, 20, 23, 26):
        cv.hline(21, 22, rung_y, st[4])
        cv.hline(21, 22, rung_y + 1, ch[2])  # rusty rung underside

    # --- 4) Secondary Iron Mooring Ring (`係船環`) on Wall Face at x=43..45, y=14..18 ---
    cv.rect(43, 14, 45, 16, st[2])
    cv.set(44, 14, st[5])
    # Hanging iron ring + rust streak below
    cv.box(43, 16, 45, 18, ku[2], None)
    cv.set(43, 17, st[4])
    cv.vline(44, 19, 23, ch[3])

    # --- 5) Three Heavy Weathered Black Rubber Tire Fenders (cx=9, 32, 54) ---
    for tcx in (9, 32, 54):
        draw_rubber_tire_fender(cv, tcx, 20)

    return cv.save("jp-j05-breakwater-wall.png")


# ---------------------------------------------------------------------------
# 9. jp-j05-sea-shrine-torii (64x48, 4x3, Class C)
# ---------------------------------------------------------------------------

def gen_sea_shrine_torii() -> Path:
    """
    Miyajima/Oarai style vermilion wooden shrine torii gate standing directly in blue coastal ripples
    with barnacled stone bases. Center walk-through archway MUST be cleanly alpha=0 above water ripples!
    """
    cv = Canvas(64, 48)
    rd = R["red"]
    mp = R["maple"]
    orng = R["orange"]
    yl = R["yellow"]
    ku = R["kuro"]
    ib = R["ibushi"]
    st_stone = R["stone"]
    cr = R["cream"]
    ms = R["moss"]
    bl = R["blue"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    nv = R["navy"]

    # --- 1) Shallow Blue Coastal Water Ripples along Seafloor Base ONLY (y=42..46) ---
    # Left & Right broad ripple beds around the submerged pillars + low continuous 4px coastal swell at y=43..46
    # so the entire walk-through archway above (x=20..43, y=18..41) remains 100% transparent (alpha=0)!
    cv.ellipse(14, 44, 12.5, 2.8, bl[2])
    cv.ellipse(49, 44, 12.5, 2.8, bl[2])
    cv.rect(4, 43, 59, 45, tl[2])
    cv.hline(7, 56, 42, bl[3])
    cv.hline(6, 57, 46, bl[1])

    # Shimmering vermilion reflection ripples under the pillars + sparkling white sea-foam ripples!
    for rx in (12, 13, 15, 16, 17, 45, 46, 48, 49, 50):
        cv.set(rx, 44, rd[2])
        cv.set(rx, 45, mp[2])
    for wx, wy in (
        (5, 44), (6, 44), (9, 43), (10, 43), (18, 45), (19, 45),
        (24, 44), (25, 44), (31, 43), (32, 43), (38, 45), (39, 45),
        (43, 43), (44, 43), (52, 44), (53, 44), (57, 44), (58, 44),
    ):
        cv.set(wx, wy, wh[6] if wx % 2 == 0 else gl[5])

    # --- 2) Ryobu-Torii Outrigger Stabilizer Posts (`控柱` / `稚児柱`) Flanking Main Pillars ---
    # Left stabilizer assembly (x=6..9, y=26..42) & Right stabilizer assembly (x=54..57, y=26..42)
    out_tones = [mp[1], orng[4], rd[4], rd[2], rd[0]]
    for ox in (6, 54):
        # 4px cylindrical vermilion stabilizer post (y=27..37)
        for y in range(27, 38):
            cv.set(ox, y, out_tones[1])
            cv.set(ox + 1, y, out_tones[2])
            cv.set(ox + 2, y, out_tones[3])
            cv.set(ox + 3, y, out_tones[4])
        # Dark copper/bark 3/4 cap on stabilizer post (y=25..26)
        cv.hline(ox, ox + 3, 25, ib[4])
        cv.hline(ox, ox + 3, 26, ku[1])
        # Submerged barnacled stone sleeve on stabilizer foot (y=38..42)
        cv.rect(ox, 38, ox + 3, 42, st_stone[3])
        cv.vline(ox, 38, 42, st_stone[5])
        cv.vline(ox + 3, 38, 42, st_stone[1])
        cv.hline(ox, ox + 3, 41, ms[1])
        cv.set(ox + 1, 39, cr[5])

    # Horizontal cross-ties connecting outrigger posts to main pillars (y=29..30 & y=35..36)
    for ty in (29, 35):
        cv.hline(10, 13, ty, rd[4])
        cv.hline(10, 13, ty + 1, rd[1])
        cv.hline(50, 53, ty, rd[4])
        cv.hline(50, 53, ty + 1, rd[1])

    # --- 3) Main Twin Cylindrical Vermilion Hinoki Pillars (Left x=14..19, Right x=44..49, y=8..42) ---
    pil_tones = [mp[1], orng[4], rd[4], rd[3], rd[2], rd[0]]
    for px0 in (14, 44):
        for y in range(8, 36):
            for dx in range(6):
                cv.set(px0 + dx, y, pil_tones[dx])
        # Upper neck shadow directly under Shimaki (y=9..10) & under Nuki (y=18)
        cv.hline(px0, px0 + 5, 9, rd[0])
        cv.hline(px0, px0 + 5, 18, rd[0])

        # Barnacled Stone Kamebara / Nemaki Base Sleeves (`根巻`, x=px0-1..px0+6, y=35..42)
        # 3/4 elliptical stone collar top at y=35
        cv.hline(px0 - 1, px0 + 6, 35, st_stone[5])
        cv.set(px0 + 6, 35, st_stone[2])
        for y in range(36, 43):
            draw_cyl_band(
                cv,
                y,
                px0 - 1,
                px0 + 6,
                [st_stone[1], st_stone[5], st_stone[4], st_stone[3], st_stone[2], st_stone[0]],
            )
        # Encrusted pale barnacles (`フジツボ`) & dark tidal moss on lower submerged stone base (y=38..42)
        for bx, by in ((px0, 38), (px0 + 2, 39), (px0 + 4, 38), (px0 + 1, 40), (px0 + 5, 40)):
            cv.set(bx, by, cr[5] if (bx + by) % 2 == 0 else st_stone[6])
        for mx in range(px0 - 1, px0 + 7):
            cv.set(mx, 41, ms[2] if mx < px0 + 3 else ms[0])
            cv.set(mx, 42, ms[0] if mx % 2 == 0 else R["foliage"][0])
        # White water foam collar hugging main pillar base at y=43
        cv.hline(px0 - 1, px0 + 6, 43, wh[6])
        cv.set(px0 + 6, 43, gl[5])

    # --- 4) Lower Horizontal Tie-Beam: Nuki (`貫`, y=14..17, x=7..56) & Wedges (`楔`) ---
    cv.hline(7, 56, 14, orng[4])    # 3/4 top edge of Nuki beam
    cv.rect(7, 15, 56, 16, rd[3])   # vermilion front face
    cv.hline(7, 56, 15, rd[4])
    cv.hline(7, 56, 17, rd[0])      # bottom eave shadow edge
    # End-grain bevels on projecting Nuki tenons (x=7..8 and x=55..56)
    cv.vline(7, 14, 17, orng[5])
    cv.vline(56, 14, 17, rd[0])
    # Dark wooden Kusabi wedges flanking both pillars
    for wx in (13, 20, 43, 50):
        cv.vline(wx, 13, 14, ku[2])

    # Daiwa (`台輪`) sculptural pillar capital rings just under Shimaki (y=9..10)
    for px0 in (13, 43):
        cv.hline(px0, px0 + 7, 9, ku[2])
        cv.hline(px0, px0 + 7, 10, ku[1])

    # --- 5) Graceful Curved Top Roof Lintels: Kasagi (`笠木`, y=1..7) & Shimaki (`島木`, y=5..8) ---
    # Classic Japanese Myojin/Itsukushima sori upward curve: center flat around y=3..4, sweeping up 2px at wingtips!
    for x in range(2, 62):
        dist = abs(x - 31.5)
        lift = 2 if dist >= 24 else (1 if dist >= 17 else 0)
        yk = 3 - lift  # Kasagi top y

        # Dark hinoki-bark / copper-shingled 3/4 Kasagi roof cap (3px visible 3/4 top + dark eave line)
        cv.set(x, yk, ib[5] if x < 48 else ib[3])       # bright back-top ridge highlight
        cv.set(x, yk + 1, ib[3] if x < 52 else ib[2])   # 3/4 sloped roof upper plane
        cv.set(x, yk + 2, ku[2])                        # roof front lip
        cv.set(x, yk + 3, ku[0])                        # crisp dark roof eave line

        # Vermilion Shimaki beam tucked directly beneath Kasagi (x=5..58)
        if 5 <= x <= 58:
            cv.set(x, yk + 4, orng[4] if lift > 0 else rd[4])
            cv.set(x, yk + 5, rd[3])
            cv.set(x, yk + 6, rd[1] if x > 10 else rd[2])

    # Slanted carved wingtip end-cuts on Kasagi & Shimaki (x=2..4 and x=59..61)
    cv.set(1, 1, ib[5])
    cv.set(62, 1, ku[1])
    # Decorative gold-brass end-cap fittings (`金具`) at Kasagi wingtips
    for gx in (2, 3, 60, 61):
        cv.set(gx, 2, yl[4])

    # --- 6) Center Strut & Sacred Blue-and-Gold Shrine Nameplate (`扁額`, x=28..35, y=7..16) ---
    # Outer ornate gold-lacquered frame (x=28..35, y=7..15)
    cv.box(28, 7, 35, 15, yl[4], nv[1])
    cv.hline(28, 35, 7, yl[5])
    cv.vline(28, 7, 15, yl[5])
    cv.vline(35, 7, 15, yl[2])
    cv.hline(28, 35, 16, rd[0])
    # Sacred gold vertical kanji calligraphy strokes inside deep indigo plaque (`嚴島` / `海神社` feel)
    for kx, ky in ((31, 9), (32, 9), (31, 10), (31, 12), (32, 12), (31, 13), (32, 14)):
        cv.set(kx, ky, yl[5])

    # --- 7) Explicit Safety Guarantee: Open Walk-Through Archway & Upper Transom Windows == CLEAR ---
    cv.clear_rect(20, 10, 27, 13)
    cv.clear_rect(36, 10, 43, 13)
    cv.clear_rect(20, 18, 43, 41)

    for ay in range(18, 42):
        for ax in range(20, 44):
            assert cv.get(ax, ay) == CLEAR, f"Center archway must be alpha=0 at ({ax},{ay})"

    return cv.save("jp-j05-sea-shrine-torii.png")


# ---------------------------------------------------------------------------
# 10. jp-j05-tide-warning-pole (16x48, 1x3, Class C)
# ---------------------------------------------------------------------------

def gen_tide_warning_pole() -> Path:
    """
    Yellow-and-black Japanese breakwater safety caution sign pole warning of high waves
    beside a vertical graduated tidal depth gauge strip (16x48, 1x3, Class C).
    """
    cv = Canvas(16, 48)
    yl = R["yellow"]
    ku = R["kuro"]
    st = R["steel"]
    co = R["concrete"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    rd = R["red"]
    ms = R["moss"]

    # --- 1) Ground Contact Shadow & 3/4 Concrete Breakwater Curb Socket Base (x=2..14, y=40..46) ---
    cv.hline(3, 14, 46, ku[0])
    cv.rect(2, 40, 13, 42, co[6])   # 3px 3/4 top face of concrete base block
    cv.hline(2, 13, 42, co[5])
    cv.rect(2, 43, 13, 45, co[3])   # front vertical face
    cv.hline(2, 13, 45, co[1])
    cv.vline(13, 40, 45, co[2])
    # Wet harbor moss & rust bolt flecks on base
    cv.set(3, 45, ms[1])
    cv.set(12, 44, ms[2])
    cv.set(6, 41, R["cha"][3])

    # --- 2) Left Galvanized Steel Sign Pole (x=5..7, y=2..41) ---
    cv.hline(5, 7, 2, wh[6])        # rounded 3/4 pipe cap
    cv.vline(5, 3, 41, st[5])       # sunlit left cylinder edge
    cv.vline(6, 3, 41, st[3])       # mid steel
    cv.vline(7, 3, 41, st[1])       # shaded right edge
    cv.hline(4, 8, 41, st[2])       # base flange collar on concrete

    # --- 3) Upper Yellow-and-Black High-Wave Caution Signboard (`高波注意`, x=1..10, y=5..21) ---
    # 1px top steel frame lip + right/bottom drop shadow
    cv.rect(1, 5, 10, 21, ku[1])
    cv.hline(1, 10, 5, st[5])       # 3/4 top aluminum bezel
    # Diagonal yellow-and-black hazard stripes along top bar (y=6..7) & bottom bar (y=20..21)
    for sx in range(1, 11):
        top_yel = ((sx) // 2) % 2 == 0
        bot_yel = ((sx + 1) // 2) % 2 == 0
        cv.set(sx, 6, yl[4] if top_yel else ku[1])
        cv.set(sx, 7, yl[4] if ((sx - 1) // 2) % 2 == 0 else ku[1])
        cv.set(sx, 20, yl[4] if bot_yel else ku[1])
        cv.set(sx, 21, yl[3] if ((sx) // 2) % 2 == 0 else ku[0])

    # Vivid safety-yellow main warning field (x=1..10, y=8..19)
    cv.box(1, 8, 10, 19, ku[1], yl[4])
    cv.hline(2, 9, 8, yl[5])

    # Crisp Crashing High-Wave Pictogram (`高波`) inside sign (x=2..9, y=9..15)!
    # Dark seawall ledge on right (x=7..9, y=13..15) being overtopped by a curling blue-black wave crest!
    cv.rect(7, 13, 9, 15, ku[2])
    # Sweeping curling wave crest rising from left (x=2..7, y=9..15)
    for wx, wy, wcol in (
        (2, 15, bl[1]), (3, 15, bl[1]), (4, 15, bl[1]), (5, 15, bl[1]), (6, 15, bl[1]),
        (2, 14, bl[2]), (3, 14, bl[2]), (4, 14, bl[2]), (5, 14, bl[1]),
        (2, 13, bl[3]), (3, 13, bl[2]), (4, 13, bl[2]),
        (3, 12, bl[3]), (4, 12, bl[2]), (5, 12, bl[2]),
        (4, 11, bl[3]), (5, 11, bl[3]), (6, 11, bl[2]), (7, 11, wh[6]),
        (5, 10, wh[6]), (6, 10, bl[3]), (7, 10, bl[2]), (8, 11, wh[6]),
        (8, 12, bl[3]),
    ):
        cv.set(wx, wy, wcol)

    # Bold red/black warning text bars below wave graphic (`キケン` / `注意`, y=17..18)
    cv.hline(3, 8, 17, rd[3])
    for tx in (3, 5, 6, 8):
        cv.set(tx, 18, ku[1])

    # --- 4) Lower Auxiliary Red-Bordered "FALL / SLIPPERY" Mini Sign Plate (x=2..9, y=24..30) ---
    cv.box(2, 24, 9, 30, rd[3], wh[6])
    cv.hline(2, 9, 24, cw[5])
    cv.hline(3, 8, 25, rd[3])       # red danger header bar
    cv.set(4, 27, ku[1])
    cv.set(6, 27, ku[1])
    cv.set(5, 28, ku[2])
    cv.set(7, 28, ku[2])

    # --- 5) Right Vertical Enamel Tidal Depth Gauge Staff (`潮位標 / 量水標`, x=11..14, y=10..42) ---
    # Horizontal steel mounting brackets clamping gauge staff to pole at y=19 and y=34 (open gap elsewhere!)
    cv.hline(8, 11, 19, st[3])
    cv.hline(8, 11, 34, st[3])

    # 3/4 Top cap of depth gauge staff (x=11..14, y=10)
    cv.hline(11, 14, 10, st[5])
    # Dark steel backing channel on right edge (x=14, y=11..41)
    cv.vline(14, 11, 41, st[1])

    # Enamel metric ruler face (x=11..13, y=11..41):
    # Top red storm-surge danger zone (y=11..15), middle white/blue meter zones (y=16..37), wet green base (y=38..41)
    cv.rect(11, 11, 13, 15, rd[3])
    cv.vline(11, 11, 15, rd[4])
    for gy in (12, 14):
        cv.hline(12, 13, gy, wh[6])

    cv.rect(11, 16, 13, 37, wh[6])
    cv.vline(13, 16, 37, cw[3])
    # Crisp alternating blue/dark graduation E-ticks every 2px + red 1m major band at y=26..27!
    for gy in range(17, 37, 2):
        if gy in (25, 27):
            cv.hline(11, 13, gy, rd[3])
        else:
            tick_col = bl[2] if (gy // 2) % 2 == 0 else ku[2]
            cv.hline(12, 13, gy, tick_col)
            if gy % 4 == 1:
                cv.set(11, gy, tick_col)

    # Wet tidal algae & high-water mark at bottom of depth gauge (y=38..41)
    cv.rect(11, 38, 13, 39, ms[2])
    cv.rect(11, 40, 13, 41, ms[0])

    return cv.save("jp-j05-tide-warning-pole.png")


# ---------------------------------------------------------------------------
# 4x QA Contact Sheet Builder (with labels & 1x corner thumbnails)
# ---------------------------------------------------------------------------

ITEMS_META = [
    ("jp-j05-tetrapod-single", "2x2 (32x32) C | single tetrapod"),
    ("jp-j05-tetrapod-cluster", "4x2 (64x32) C | tetrapods + foam"),
    ("jp-j05-tetrapod-mossy", "3x2 (48x32) C | mossy + seagull"),
    ("jp-j05-lighthouse-white", "2x4 (32x64) C | white lighthouse"),
    ("jp-j05-lighthouse-red", "2x4 (32x64) C | red lighthouse"),
    ("jp-j05-lighthouse-rust", "2x4 (32x64) C | rusted cape lighthouse"),
    ("jp-j05-buoy-red-beacon", "2x2 (32x32) C | channel buoy"),
    ("jp-j05-breakwater-wall", "4x2 (64x32) A | harbor quay + tires"),
    ("jp-j05-sea-shrine-torii", "4x3 (64x48) C | sea torii (arch alpha=0)"),
    ("jp-j05-tide-warning-pole", "1x3 (16x48) C | wave sign + tide gauge"),
]


def build_preview_4x(paths: list[Path]) -> Path:
    cols = 2
    rows = 5
    cell_w, cell_h = 440, 330
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "J05_B04 - Tetrapods, Breakwater, Lighthouses, Buoy & Sea Torii 10-Pack | 4x QA + 1x Thumb | fable-city.json",
        fill=(232, 236, 245, 255),
    )

    by_stem = {p.stem: p for p in paths}
    for idx, (stem, sub) in enumerate(ITEMS_META):
        p = by_stem[stem]
        im = Image.open(p).convert("RGBA")
        w, h = im.size
        c, r = idx % cols, idx // cols
        x0 = c * cell_w
        y0 = hdr_h + r * cell_h

        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(36, 40, 52, 255),
            outline=(72, 80, 98, 255),
        )
        draw.text((x0 + 14, y0 + 12), f"{idx + 1}. {stem}", fill=(246, 224, 136, 255))
        draw.text((x0 + 14, y0 + 27), sub, fill=(172, 182, 202, 255))

        # 1x actual-size thumbnail box in top-right corner of cell
        thumb_pad = 6
        tx1 = x0 + cell_w - 14
        tx0 = tx1 - (w + thumb_pad * 2)
        ty0 = y0 + 12
        ty1 = ty0 + (h + thumb_pad * 2)
        draw.rectangle([tx0, ty0, tx1, ty1], fill=(26, 29, 38, 255), outline=(88, 98, 120, 255))
        sheet.alpha_composite(im, (tx0 + thumb_pad, ty0 + thumb_pad))
        draw.text((tx0, ty1 + 2), "1x", fill=(140, 150, 170, 255))

        # 4x checkerboard stage centered in lower cell area
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        sx = x0 + (cell_w - im4.width) // 2
        sy = y0 + 54 + ((cell_h - 66) - im4.height) // 2
        chk = 8
        for cy in range(0, im4.height, chk):
            for cx in range(0, im4.width, chk):
                tone = (48, 53, 68, 255) if ((cx // chk) + (cy // chk)) % 2 == 0 else (40, 44, 58, 255)
                draw.rectangle(
                    [
                        sx + cx,
                        sy + cy,
                        min(sx + im4.width - 1, sx + cx + chk - 1),
                        min(sy + im4.height - 1, sy + cy + chk - 1),
                    ],
                    fill=tone,
                )
        draw.rectangle([sx - 1, sy - 1, sx + im4.width, sy + im4.height], outline=(92, 102, 126, 255))
        sheet.alpha_composite(im4, (sx, sy))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    builders = [
        gen_tetrapod_single,
        gen_tetrapod_cluster,
        gen_tetrapod_mossy,
        gen_lighthouse_white,
        gen_lighthouse_red,
        gen_lighthouse_rust,
        gen_buoy_red_beacon,
        gen_breakwater_wall,
        gen_sea_shrine_torii,
        gen_tide_warning_pole,
    ]
    paths = [fn() for fn in builders]
    sheet = build_preview_4x(paths)
    print(f"Generated {len(paths)} sprites in {PIECES_DIR}")
    print(f"Wrote 4x QA sheet -> {sheet}")


if __name__ == "__main__":
    main()
