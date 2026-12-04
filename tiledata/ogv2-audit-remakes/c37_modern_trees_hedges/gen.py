#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c37_modern_trees_hedges.

Generates 10 Gold-standard 16px-grid 3/4 top-down urban trees & trimmed hedges
for `modern_city`:
  1. mc-ogv2-prop-blossom-a.png     (32x48, 2x3) - Lush spring sakura street tree A
  2. mc-ogv2-prop-blossom-b.png     (32x48, 2x3) - Sweeping asymmetric sakura tree B
  3. mc-ogv2-prop-ginkgo-a.png      (32x48, 2x3) - Autumn Seoul flame ginkgo tree A
  4. mc-ogv2-prop-ginkgo-b.png      (32x48, 2x3) - Taller twin-lobed golden ginkgo B
  5. mc-ogv2-prop-street-tree-a.png (32x48, 2x3) - Lush summer zelkova street tree A
  6. mc-ogv2-prop-street-tree-b.png (32x48, 2x3) - Fuller irregular summer oak tree B
  7. mc-ogv2-prop-hedge-a.png       (32x16, 2x1) - Horizontal 3/4 trimmed boxwood hedge A
  8. mc-ogv2-prop-hedge-b.png       (32x16, 2x1) - Horizontal 3/4 flowering hedge B
  9. mc-ogv2-prop-hedge-v-a.png     (16x32, 1x2) - Vertical 3/4 trimmed boxwood hedge A
 10. mc-ogv2-prop-hedge-v-b.png     (16x32, 1x2) - Vertical 3/4 flowering hedge B

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (pv=0),
binary alpha 0/255 (av=0), and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


def _ihash(x: int, y: int, seed: int) -> int:
    """Deterministic integer pixel hash for crisp leaf-tuft variation."""
    h = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) & 0xFFFF


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def opaque(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 255

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint opaque 2-tone ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def dappled_tree_shadow(self, cx: float, cy: float, rx: float, ry: float, seed: int) -> None:
        """Serrated leaf-dappled pavement shadow matching Gold `mc-c-city-tree-keyaki`."""
        x0 = max(0, int(cx - rx - 2))
        x1 = min(self.w - 1, int(cx + rx + 2))
        y0 = max(0, int(cy - ry - 1))
        y1 = min(self.h - 1, int(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                # Serrated jagged edge teeth every 2px horizontally
                tooth = (((x * 3 + y * 5 + seed) % 5) - 2) * 0.075
                d = dx * dx + dy * dy + tooth
                if d <= 0.72:
                    self.shadow(x, y, inner=True)
                elif d <= 1.03:
                    # Crisp notched leaf-shadow fringe
                    if (_ihash(x, y, seed) % 4) != 0:
                        self.shadow(x, y, inner=False)

    def save(self, filename: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# Shared Multi-Cluster Foliage & Trunk Sculpting Primitives (Keyaki Grammar)
# =============================================================================
def _puff_mask(
    w: int,
    h: int,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    seed: int,
    lobes: int = 9,
) -> set[tuple[int, int]]:
    """Build an organic serrated leaf-cluster mask (NEVER a smooth ellipse)."""
    pts: set[tuple[int, int]] = set()
    x0 = max(0, int(cx - rx - 3))
    x1 = min(w - 1, int(cx + rx + 3))
    y0 = max(0, int(cy - ry - 3))
    y1 = min(h - 1, int(cy + ry + 3))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            # Flatten underside slightly for 3/4 canopy weight
            if dy > 0.15:
                dy *= 1.12
            ang = math.atan2(dy, dx)
            # Stepped angular leaf-tuft lobes + serrated pixel notches
            sector = int(((ang + math.pi) / (2.0 * math.pi)) * lobes * 2)
            lobe_push = ((_ihash(sector, seed, 17) % 7) - 3) * 0.065
            fine_notch = ((_ihash(x // 2, y, seed + 31) % 5) - 2) * 0.055
            r_lim = 1.0 + lobe_push + fine_notch
            if dx * dx + dy * dy <= r_lim * r_lim:
                pts.add((x, y))

    # Add 2-3px protruding serrated leaf-blade tips on upper/side perimeter
    extra: set[tuple[int, int]] = set()
    for (x, y) in pts:
        n_out = sum(1 for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if (nx, ny) not in pts)
        if n_out >= 1 and (_ihash(x, y, seed + 99) % 5 == 0):
            ox = x + (-1 if x < cx - 1 else (1 if x > cx + 1 else 0))
            oy = y + (-1 if y < cy else 0)
            if 0 <= ox < w and 0 <= oy < h:
                extra.add((ox, oy))
    pts |= extra

    # Prune isolated 1px whiskers that lack 2 orthogonal neighbors so tufts stay chunky
    cleaned: set[tuple[int, int]] = set()
    for (x, y) in pts:
        nb = sum(1 for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if (nx, ny) in pts)
        if nb >= 2 or ((x - 1, y) in pts and (x, y + 1) in pts) or ((x + 1, y) in pts and (x, y + 1) in pts):
            cleaned.add((x, y))
    return cleaned


def paint_foliage_puff(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    tones: list[RGBA],
    seed: int,
    *,
    lit_bias: int = 0,
    cast_crevice: bool = True,
    accent_light: RGBA | None = None,
    accent_mid: RGBA | None = None,
) -> None:
    """Paint one layered 3/4 leaf puff with overhang crevice shadow & 2-4px leaf tufts.

    `tones` is a 7-step dark-to-light ramp:
      tones[0]: deepest outline / interior cavity
      tones[1]: deep pocket shadow
      tones[2]: lower-belly shaded leaf cluster
      tones[3]: mid-shaded leaf body
      tones[4]: sunlit midtone leaf tuft
      tones[5]: bright upper-left leaf cluster
      tones[6]: crisp upper-left crown highlight
    """
    pts = _puff_mask(c.w, c.h, cx, cy, rx, ry, seed)
    if not pts:
        return

    # 1. Cast deep overhang crevice shadow onto previously drawn lower/back puffs!
    if cast_crevice:
        for (x, y) in pts:
            for sx, sy, s_idx in ((x + 1, y + 1, 0), (x + 1, y + 2, 1), (x, y + 2, 1)):
                if (sx, sy) not in pts and c.opaque(sx, sy):
                    cur = c.get(sx, sy)
                    # Only darken foliage pixels, leave sky transparent
                    if cur not in (R["ink"][0], R["ink"][1]):
                        c.set(sx, sy, tones[s_idx])

    # 2. Base shaded fill & material-tinted silhouette rim (lighter on upper-left, dark on bottom-right)
    rim: set[tuple[int, int]] = set()
    for (x, y) in pts:
        is_rim = any((nx, ny) not in pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_rim:
            rim.add((x, y))
            rel = ((x - cx) / max(1.0, rx)) + ((y - cy) / max(1.0, ry))
            if rel < -0.55:
                c.set(x, y, tones[min(6, max(1, 2 + max(0, lit_bias)))])
            elif rel < 0.15:
                c.set(x, y, tones[1])
            else:
                c.set(x, y, tones[0])
        else:
            # Directional illumination from top-left (-0.65, -0.75)
            nx_v = (x - cx) / max(1.0, rx)
            ny_v = (y - cy) / max(1.0, ry)
            illum = -(0.62 * nx_v + 0.78 * ny_v)  # -1.3 (bottom-right) .. +1.3 (top-left)
            idx = int(round(3.1 + illum * 2.1 + lit_bias * 0.65))
            idx = max(1, min(5, idx))
            c.set(x, y, tones[idx])

    # 3. Stamp discrete 3-5px miniature leaf-blade tufts from bottom to top for crisp 16-bit clumping!
    interior = sorted((y, x) for (x, y) in (pts - rim))
    for y, x in interior:
        # Staggered 3x2 / V-shaped leaf-tuft grid inside the puff
        gx = (x + (y % 2) * 2 + seed) % 4
        gy = (y + (x // 3) + seed) % 3
        if gx != 0 or gy != 0:
            continue
        nx_v = (x - cx) / max(1.0, rx)
        ny_v = (y - cy) / max(1.0, ry)
        illum = -(0.60 * nx_v + 0.80 * ny_v) + (lit_bias * 0.28)

        if illum > 0.42:
            hi = accent_light if (accent_light and (_ihash(x, y, seed) % 3 == 0)) else tones[6]
            mid = tones[5]
            tuck = tones[3]
        elif illum > -0.05:
            hi = accent_mid if (accent_mid and (_ihash(x, y, seed) % 3 == 0)) else tones[5]
            mid = tones[4]
            tuck = tones[2]
        elif illum > -0.50:
            hi = tones[4]
            mid = tones[3]
            tuck = tones[1]
        else:
            hi = tones[3]
            mid = tones[2]
            tuck = tones[0]

        # Paint a crisp 4-pixel angled leaf tuft + 1px dark tuck pocket underneath
        for tx, ty, tcol in (
            (x, y, hi),
            (x - 1, y, mid),
            (x + 1, y, mid),
            (x - 1, y + 1, mid),
            (x, y + 1, tuck),
        ):
            if (tx, ty) in pts and (tx, ty) not in rim:
                c.set(tx, ty, tcol)


def paint_trunk_and_roots(
    c: Canvas,
    bark_tones: list[RGBA],
    *,
    x_center: float = 15.5,
    lean_dx: float = 0.0,
    y_top: int = 28,
    y_bot: int = 43,
    half_w: float = 2.0,
    knot_y: int | None = 35,
    lenticels: RGBA | None = None,
) -> None:
    """Paint gnarled 3/4 bark trunk with sunlit left ridge, bark furrows & flared roots.

    `bark_tones` = [outline_dark, shadow_bark, mid_bark, lit_bark, highlight_bark].
    """
    b0, b1, b2, b3, b4 = bark_tones
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / span  # 0 at canopy collar -> 1 at root flare
        cx = x_center + lean_dx * (1.0 - t)
        # Flare smoothly at collar (top) and root buttresses (bottom)
        flare = 0.0
        if t > 0.72:
            flare = ((t - 0.72) / 0.28) ** 1.5 * 2.3
        elif t < 0.18:
            flare = (0.18 - t) * 4.5
        hw = half_w + flare
        xl = int(round(cx - hw))
        xr = int(round(cx + hw))
        for x in range(xl, xr + 1):
            # Under-canopy collar shadow at very top of trunk
            if y <= y_top + 2:
                col = b0 if x >= cx else b1
            elif x == xl:
                col = b1 if t > 0.85 else b0
            elif x == xr:
                col = b0
            else:
                rel = (x - xl) / max(1, xr - xl)
                if rel <= 0.34:
                    col = b4 if (y % 3 != 0 and y > y_top + 3) else b3
                elif rel <= 0.64:
                    col = b2 if ((x + y) % 4 != 0) else b1
                else:
                    col = b1
            c.set(x, y, col)

    # Root toes gripping the pavement shadow on bottom row
    rcx = int(round(x_center))
    for rx_off, ry_off, rcol in (
        (-int(half_w) - 2, y_bot, b2),
        (-int(half_w) - 1, y_bot + 1, b3),
        (-int(half_w), y_bot + 1, b1),
        (0, y_bot + 1, b2),
        (1, y_bot + 1, b1),
        (int(half_w) + 1, y_bot + 1, b0),
        (int(half_w) + 2, y_bot, b0),
    ):
        c.set(rcx + rx_off, ry_off, rcol)

    # Bark knot or horizontal cherry lenticels
    if knot_y is not None:
        kx = int(round(x_center + lean_dx * 0.4))
        c.set(kx, knot_y, b0)
        c.set(kx - 1, knot_y, b3)
    if lenticels is not None:
        for ly in range(y_top + 4, y_bot - 2, 3):
            lx = int(round(x_center + lean_dx * ((y_bot - ly) / span))) - (ly % 2)
            c.set(lx, ly, lenticels)


def paint_branch_limb(
    c: Canvas,
    pts: list[tuple[int, int]],
    dark_col: RGBA,
    lit_col: RGBA,
) -> None:
    """Paint a 2px-thick gnarled branch limb (lit upper/left pixel + dark lower/right)."""
    for bx, by in pts:
        c.set(bx, by, lit_col)
        c.set(bx + 1, by, dark_col)
        c.set(bx, by + 1, dark_col)


# =============================================================================
# 1. mc-ogv2-prop-blossom-a.png (32x48) - Lush Spring Sakura Street Tree A
# =============================================================================
def gen_blossom_a() -> Path:
    c = Canvas(32, 48)
    pnk, kin, wht, crm = R["pink"], R["kinari"], R["white"], R["cream"]
    dw, cha, fol = R["darkwood"], R["cha"], R["foliage"]

    # Ground dappled shadow
    c.dappled_tree_shadow(16.0, 43.2, 10.2, 3.0, seed=101)

    # Cherry bark trunk + spreading Y-fork boughs
    cherry_bark = [dw[0], dw[1], cha[2], cha[3], cha[4]]
    paint_trunk_and_roots(
        c, cherry_bark, x_center=15.5, lean_dx=0.0, y_top=28, y_bot=43,
        half_w=2.0, knot_y=36, lenticels=kin[1],
    )
    paint_branch_limb(c, [(13, 28), (12, 26), (10, 24), (9, 22)], dw[0], cha[2])
    paint_branch_limb(c, [(17, 28), (18, 26), (19, 24), (21, 22)], dw[0], cha[2])

    # 7-step sakura petal tone ramp (blush-pink + cream-white sunlit crests, plum-rose cavities)
    sakura_tones = [pnk[0], pnk[1], pnk[2], pnk[3], pnk[4], pnk[5], wht[6]]

    # Back & lower sakura puffs first -> upper-left sunlit crown puffs last
    paint_foliage_puff(c, 8.0, 24.5, 6.4, 5.0, sakura_tones, seed=11, lit_bias=-1, cast_crevice=False)
    paint_foliage_puff(c, 23.5, 25.0, 6.6, 5.2, sakura_tones, seed=12, lit_bias=-1)
    paint_foliage_puff(c, 15.0, 26.5, 5.6, 4.2, sakura_tones, seed=13, lit_bias=-1)
    paint_foliage_puff(c, 22.5, 14.5, 7.2, 6.2, sakura_tones, seed=14, lit_bias=0, accent_light=crm[6])
    paint_foliage_puff(c, 8.5, 14.0, 7.2, 6.2, sakura_tones, seed=15, lit_bias=1, accent_light=crm[6], accent_mid=kin[4])
    paint_foliage_puff(c, 13.5, 18.5, 6.2, 5.2, sakura_tones, seed=16, lit_bias=1, accent_light=wht[6])
    paint_foliage_puff(c, 15.0, 7.2, 7.0, 5.8, sakura_tones, seed=17, lit_bias=1, accent_light=crm[6], accent_mid=kin[5])

    # Deliberate cherry-bough peek window inside right-lower canopy cleft (authentic depth!)
    for bx, by, bcol in [
        (18, 23, pnk[0]), (19, 23, dw[1]), (18, 24, cha[2]), (19, 24, dw[0]),
        (17, 25, cha[2]), (18, 25, dw[0]),
    ]:
        c.set(bx, by, bcol)

    # Fresh spring leaf-bud accents at outer twig tips
    for lx, ly, lcol in [(3, 12, fol[5]), (4, 12, fol[4]), (28, 14, fol[4]), (14, 2, fol[5]), (26, 26, fol[3])]:
        c.set(lx, ly, lcol)

    # Fallen sakura petals scattered across ground shadow & base
    for px, py, pcol in [
        (7, 43, pnk[5]), (8, 43, pnk[4]), (10, 45, wht[6]), (12, 46, pnk[4]),
        (19, 45, pnk[5]), (20, 45, pnk[3]), (23, 44, wht[6]), (25, 42, pnk[4]),
        (5, 41, pnk[4]), (27, 45, pnk[3]),
    ]:
        c.set(px, py, pcol)

    return c.save("mc-ogv2-prop-blossom-a.png")


# =============================================================================
# 2. mc-ogv2-prop-blossom-b.png (32x48) - Sweeping Asymmetric Sakura Tree B
# =============================================================================
def gen_blossom_b() -> Path:
    c = Canvas(32, 48)
    pnk, kin, wht, maple = R["pink"], R["kinari"], R["white"], R["maple"]
    dw, cha, fol = R["darkwood"], R["cha"], R["foliage"]

    # Asymmetric wider shadow shifted slightly right with sweeping crown
    c.dappled_tree_shadow(16.8, 43.4, 10.8, 3.0, seed=202)

    # Graceful leaning cherry trunk (roots x=13.5 -> collar leaning right to x=16.0)
    cherry_bark = [dw[0], dw[1], cha[1], cha[3], cha[4]]
    paint_trunk_and_roots(
        c, cherry_bark, x_center=13.8, lean_dx=2.2, y_top=28, y_bot=43,
        half_w=2.0, knot_y=37, lenticels=kin[1],
    )
    # Wide weeping left bough + ascending right bough
    paint_branch_limb(c, [(14, 29), (11, 28), (9, 27), (7, 26)], dw[0], cha[3])
    paint_branch_limb(c, [(17, 28), (19, 26), (21, 24), (23, 21)], dw[0], cha[2])

    # Richer rose-pink underside contrast for B
    sakura_b = [pnk[0], maple[1], pnk[2], pnk[3], pnk[4], pnk[5], kin[5]]

    # Distinct asymmetric silhouette: low weeping left bough + high right-sweeping twin clouds!
    paint_foliage_puff(c, 6.5, 25.8, 5.8, 4.6, sakura_b, seed=21, lit_bias=0, cast_crevice=False, accent_light=wht[6])
    paint_foliage_puff(c, 21.0, 23.8, 7.6, 5.0, sakura_b, seed=22, lit_bias=-1)
    paint_foliage_puff(c, 25.2, 16.5, 6.0, 5.8, sakura_b, seed=23, lit_bias=0, accent_light=wht[6])
    paint_foliage_puff(c, 9.2, 17.0, 7.2, 5.8, sakura_b, seed=24, lit_bias=1, accent_light=wht[6])
    paint_foliage_puff(c, 15.2, 21.8, 5.4, 4.4, sakura_b, seed=25, lit_bias=0)
    paint_foliage_puff(c, 11.8, 9.5, 6.2, 5.2, sakura_b, seed=26, lit_bias=1, accent_light=wht[6])
    paint_foliage_puff(c, 20.5, 8.2, 7.2, 6.0, sakura_b, seed=27, lit_bias=1, accent_light=wht[6], accent_mid=pnk[5])

    # Exposed diagonal dark cherry bough cleft between left weeping puff and center
    for bx, by, bcol in [
        (11, 24, pnk[0]), (12, 24, cha[2]), (12, 25, dw[0]),
        (19, 21, pnk[0]), (20, 21, cha[2]), (20, 22, dw[0]),
    ]:
        c.set(bx, by, bcol)

    # Tiny spring calyx/leaf flecks
    for lx, ly, lcol in [(2, 24, fol[4]), (19, 2, fol[5]), (29, 15, fol[4])]:
        c.set(lx, ly, lcol)

    # Wind-drifted sakura petal trail sweeping right-front
    for px, py, pcol in [
        (8, 44, pnk[4]), (17, 44, wht[6]), (18, 45, pnk[5]), (21, 43, pnk[4]),
        (22, 45, wht[6]), (24, 44, pnk[5]), (25, 46, pnk[3]), (27, 43, pnk[4]),
        (29, 45, pnk[5]), (11, 46, pnk[3]),
    ]:
        c.set(px, py, pcol)

    return c.save("mc-ogv2-prop-blossom-b.png")


# =============================================================================
# 3. mc-ogv2-prop-ginkgo-a.png (32x48) - Autumn Seoul Street Ginkgo Tree A
# =============================================================================
def gen_ginkgo_a() -> Path:
    c = Canvas(32, 48)
    yel, org, roof = R["yellow"], R["orange"], R["rooftile"]
    stone, wood, dw = R["stone"], R["wood"], R["darkwood"]

    c.dappled_tree_shadow(15.8, 43.2, 9.8, 3.0, seed=303)

    # Textured ash-grey-brown ginkgo bark trunk
    ginkgo_bark = [dw[0], stone[1], wood[2], stone[3], stone[4]]
    paint_trunk_and_roots(
        c, ginkgo_bark, x_center=15.5, lean_dx=0.0, y_top=29, y_bot=43,
        half_w=2.0, knot_y=35,
    )
    # Vertical grey-brown bark furrow detail
    c.vline(15, 32, 42, wood[1])
    c.vline(14, 33, 41, stone[4])

    # Golden-amber, butter-yellow & warm ochre ginkgo fan-leaf ramp
    ginkgo_tones = [yel[0], org[1], org[2], yel[2], org[4], yel[4], yel[5]]

    # Iconic conical/flame pyramidal Seoul ginkgo silhouette (wide lower fan-tiers -> pointed spire!)
    paint_foliage_puff(c, 8.2, 25.2, 6.8, 4.8, ginkgo_tones, seed=31, lit_bias=0, cast_crevice=False, accent_light=org[5])
    paint_foliage_puff(c, 23.0, 25.5, 6.8, 4.8, ginkgo_tones, seed=32, lit_bias=-1, accent_mid=roof[5])
    paint_foliage_puff(c, 15.5, 27.0, 5.8, 4.0, ginkgo_tones, seed=33, lit_bias=-1)
    paint_foliage_puff(c, 21.8, 18.2, 6.5, 5.2, ginkgo_tones, seed=34, lit_bias=0, accent_mid=roof[5])
    paint_foliage_puff(c, 9.5, 17.8, 6.5, 5.2, ginkgo_tones, seed=35, lit_bias=1, accent_light=yel[5], accent_mid=org[5])
    paint_foliage_puff(c, 15.5, 17.0, 5.8, 5.0, ginkgo_tones, seed=36, lit_bias=1, accent_light=yel[5])
    paint_foliage_puff(c, 18.8, 10.8, 5.2, 4.8, ginkgo_tones, seed=37, lit_bias=0)
    paint_foliage_puff(c, 12.2, 10.2, 5.4, 4.8, ginkgo_tones, seed=38, lit_bias=1, accent_light=yel[5])
    paint_foliage_puff(c, 15.5, 5.0, 4.6, 4.2, ginkgo_tones, seed=39, lit_bias=1, accent_light=yel[5])
    # Crisp flame spire tip at y=1..2
    c.set(15, 1, yel[5]); c.set(16, 1, yel[3])
    c.set(14, 2, yel[5]); c.set(15, 2, yel[4]); c.set(16, 2, org[4])

    # Central leader bark glimpsed inside mid-lower fan cleft
    for bx, by, bcol in [
        (16, 22, yel[0]), (16, 23, stone[2]), (17, 23, dw[0]),
        (16, 24, stone[3]), (17, 24, stone[1]),
    ]:
        c.set(bx, by, bcol)

    # Scattered golden ginkgo fan leaves carpeting the base
    for lx, ly, lcol in [
        (6, 43, yel[4]), (7, 44, org[4]), (9, 45, yel[5]), (11, 44, yel[3]),
        (12, 46, org[4]), (18, 45, yel[5]), (19, 45, yel[3]), (21, 44, org[4]),
        (22, 46, yel[4]), (24, 43, org[3]), (26, 44, yel[4]),
    ]:
        c.set(lx, ly, lcol)

    return c.save("mc-ogv2-prop-ginkgo-a.png")


# =============================================================================
# 4. mc-ogv2-prop-ginkgo-b.png (32x48) - Twin-Lobed Golden Ginkgo Tree B
# =============================================================================
def gen_ginkgo_b() -> Path:
    c = Canvas(32, 48)
    yel, org, roof = R["yellow"], R["orange"], R["rooftile"]
    stone, wood, dw = R["stone"], R["wood"], R["darkwood"]

    c.dappled_tree_shadow(15.5, 43.3, 10.2, 3.0, seed=404)

    # Forked grey-brown mature ginkgo trunk
    ginkgo_bark = [dw[0], stone[1], wood[2], stone[3], stone[4]]
    paint_trunk_and_roots(
        c, ginkgo_bark, x_center=15.2, lean_dx=-0.6, y_top=28, y_bot=43,
        half_w=2.2, knot_y=36,
    )
    # Visible V-fork primary limbs reaching into the left & right twin crown lobes
    paint_branch_limb(c, [(13, 28), (12, 26), (11, 24), (10, 21)], dw[0], stone[3])
    paint_branch_limb(c, [(16, 28), (18, 26), (19, 24), (21, 21)], dw[0], stone[2])

    # Warmer burnt-orange & rich golden-amber autumn contrast for B
    ginkgo_b = [org[0], org[1], org[2], org[3], org[4], yel[4], yel[5]]

    # Distinct taller TWIN-LOBED crown (left tall spire + right secondary spire with deep V-cleft!)
    paint_foliage_puff(c, 24.0, 25.8, 6.2, 4.6, ginkgo_b, seed=41, lit_bias=-1, cast_crevice=False)
    paint_foliage_puff(c, 8.0, 23.2, 6.2, 4.8, ginkgo_b, seed=42, lit_bias=0, accent_mid=roof[5])
    paint_foliage_puff(c, 19.2, 21.5, 6.0, 4.8, ginkgo_b, seed=43, lit_bias=-1)
    paint_foliage_puff(c, 24.2, 16.5, 6.0, 5.5, ginkgo_b, seed=44, lit_bias=0, accent_mid=yel[3])
    paint_foliage_puff(c, 7.5, 15.2, 6.2, 5.6, ginkgo_b, seed=45, lit_bias=1, accent_light=yel[5])
    paint_foliage_puff(c, 12.5, 20.5, 5.4, 4.6, ginkgo_b, seed=46, lit_bias=1, accent_light=org[5])
    # Right spire lobe (reaches y=3)
    paint_foliage_puff(c, 22.0, 9.2, 5.8, 5.8, ginkgo_b, seed=47, lit_bias=1, accent_light=yel[5], accent_mid=org[5])
    # Taller left spire lobe (reaches y=1)
    paint_foliage_puff(c, 10.2, 7.2, 6.0, 6.0, ginkgo_b, seed=48, lit_bias=1, accent_light=yel[5], accent_mid=yel[4])

    # Reinforce exposed V-forked bark & burnt-orange cleft pocket at x=15..18, y=22..26
    for bx, by, bcol in [
        (15, 23, org[0]), (16, 23, org[1]), (17, 23, stone[2]), (18, 23, dw[0]),
        (16, 24, stone[3]), (17, 24, stone[1]), (16, 25, stone[3]), (17, 25, dw[0]),
    ]:
        c.set(bx, by, bcol)

    # Asymmetric golden & burnt-orange leaf drift on left & front
    for lx, ly, lcol in [
        (5, 42, yel[4]), (6, 44, yel[5]), (8, 45, org[4]), (9, 45, org[3]),
        (11, 46, yel[5]), (14, 46, org[4]), (17, 45, yel[4]), (20, 44, org[3]),
        (23, 45, yel[5]),
    ]:
        c.set(lx, ly, lcol)

    return c.save("mc-ogv2-prop-ginkgo-b.png")


# =============================================================================
# 5. mc-ogv2-prop-street-tree-a.png (32x48) - Summer Zelkova Street Tree A
# =============================================================================
def gen_street_tree_a() -> Path:
    c = Canvas(32, 48)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]

    c.dappled_tree_shadow(15.8, 43.2, 10.2, 3.0, seed=505)

    # Classic upright zelkova (keyaki) trunk + 3-way vase boughs
    zelkova_bark = [dw[0], wood[1], wood[3], cedar[3], cedar[4]]
    paint_trunk_and_roots(
        c, zelkova_bark, x_center=15.5, lean_dx=0.0, y_top=28, y_bot=43,
        half_w=2.0, knot_y=35,
    )
    c.set(16, 38, dw[1])  # second lower bark lenticel pit
    paint_branch_limb(c, [(13, 28), (11, 26), (10, 24)], dw[0], wood[3])
    paint_branch_limb(c, [(17, 28), (19, 26), (20, 24)], dw[0], wood[2])

    # Vibrant sunlit lime-emerald, deep forest & cool pine layered foliage ramp
    zelkova_tones = [fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]]

    # 7-puff spreading vase crown anchored to Gold `mc-c-city-tree-keyaki.png`
    paint_foliage_puff(c, 7.2, 23.8, 6.2, 5.0, zelkova_tones, seed=51, lit_bias=0, cast_crevice=False, accent_mid=grn[4])
    paint_foliage_puff(c, 24.0, 24.5, 6.4, 5.2, zelkova_tones, seed=52, lit_bias=-1, accent_mid=grn[2])
    paint_foliage_puff(c, 15.5, 25.8, 5.8, 4.4, zelkova_tones, seed=53, lit_bias=-1)
    paint_foliage_puff(c, 22.8, 14.8, 7.2, 6.0, zelkova_tones, seed=54, lit_bias=0, accent_light=grn[5], accent_mid=grn[3])
    paint_foliage_puff(c, 8.5, 14.2, 7.2, 6.2, zelkova_tones, seed=55, lit_bias=1, accent_light=fol[6], accent_mid=grn[4])
    paint_foliage_puff(c, 15.2, 16.8, 6.4, 5.4, zelkova_tones, seed=56, lit_bias=1, accent_light=fol[6], accent_mid=moss[4])
    paint_foliage_puff(c, 15.5, 6.8, 6.0, 5.6, zelkova_tones, seed=57, lit_bias=1, accent_light=fol[6], accent_mid=grn[4])

    # Deep pine shadow pocket & glimpsed bough fork at x=18..20, y=22..24
    for bx, by, bcol in [
        (18, 22, fol[0]), (19, 22, fol[0]), (18, 23, wood[2]), (19, 23, dw[0]),
        (12, 23, fol[0]), (13, 23, wood[3]),
    ]:
        c.set(bx, by, bcol)

    return c.save("mc-ogv2-prop-street-tree-a.png")


# =============================================================================
# 6. mc-ogv2-prop-street-tree-b.png (32x48) - Fuller Summer Oak Street Tree B
# =============================================================================
def gen_street_tree_b() -> Path:
    c = Canvas(32, 48)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]

    c.dappled_tree_shadow(15.5, 43.4, 10.8, 3.1, seed=606)

    # Sturdy thicker summer oak trunk shifted slightly left with gnarled side-stub & wide roots
    oak_bark = [dw[0], dw[2], wood[2], wood[4], cedar[4]]
    paint_trunk_and_roots(
        c, oak_bark, x_center=14.5, lean_dx=-0.8, y_top=28, y_bot=43,
        half_w=2.4, knot_y=34,
    )
    # Gnarled pruned side-stub on left of oak trunk (unique silhouette feature!)
    c.set(11, 35, cedar[4]); c.set(11, 36, wood[2]); c.set(10, 35, wood[1])
    # Heavy crooked right oak limb reaching out to low overhanging right cluster
    paint_branch_limb(c, [(16, 29), (18, 28), (20, 27), (22, 27)], dw[0], wood[3])
    paint_branch_limb(c, [(12, 28), (10, 25), (9, 23)], dw[0], wood[4])

    # Deeper emerald/olive contrast ramp for oak B
    oak_tones = [fol[0], grn[0], grn[1], fol[3], fol[4], fol[5], fol[6]]

    # Distinct rounded-irregular oak silhouette: massive upper-left dome + stepped right oak tiers!
    paint_foliage_puff(c, 24.5, 26.8, 5.8, 4.4, oak_tones, seed=61, lit_bias=-1, cast_crevice=False, accent_mid=grn[2])
    paint_foliage_puff(c, 7.0, 22.0, 6.0, 4.8, oak_tones, seed=62, lit_bias=0, accent_mid=moss[3])
    paint_foliage_puff(c, 16.5, 24.2, 6.2, 4.8, oak_tones, seed=63, lit_bias=-1)
    paint_foliage_puff(c, 24.2, 18.0, 6.2, 5.2, oak_tones, seed=64, lit_bias=0, accent_mid=grn[3])
    paint_foliage_puff(c, 21.2, 10.2, 6.4, 5.4, oak_tones, seed=65, lit_bias=0, accent_light=moss[4], accent_mid=grn[3])
    paint_foliage_puff(c, 8.8, 16.5, 7.2, 5.6, oak_tones, seed=66, lit_bias=1, accent_light=fol[6], accent_mid=moss[4])
    paint_foliage_puff(c, 11.5, 8.2, 8.2, 6.6, oak_tones, seed=67, lit_bias=1, accent_light=fol[6], accent_mid=moss[4])

    # Crooked oak bough glimpsed under the deep right overhang
    for bx, by, bcol in [
        (19, 25, fol[0]), (20, 25, grn[0]), (19, 26, wood[3]), (20, 26, dw[0]),
        (21, 26, wood[2]),
    ]:
        c.set(bx, by, bcol)

    return c.save("mc-ogv2-prop-street-tree-b.png")


# =============================================================================
# 7. mc-ogv2-prop-hedge-a.png (32x16) - Horizontal 3/4 Trimmed Boxwood Hedge A
# =============================================================================
def gen_hedge_a() -> Path:
    c = Canvas(32, 16)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    wood, dw = R["wood"], R["darkwood"]

    # Ground contact shadow (y=13..15, x=2..31) + right-side shadow extension
    for x in range(2, 31):
        c.shadow(x, 14, inner=(x <= 29))
    for x in range(3, 30):
        if x % 6 != 0:
            c.shadow(x, 15, inner=False)
    for y in range(10, 15):
        c.shadow(30, y, inner=(y >= 12))
        if y >= 11:
            c.shadow(31, y, inner=False)

    # Dark under-skirt cavity & 5 gnarled woody boxwood stems (y=12..14)
    c.rect(2, 12, 28, 13, fol[0])
    for sx in (4, 9, 15, 21, 26):
        c.set(sx, 12, wood[3])
        c.set(sx, 13, wood[4] if sx < 20 else wood[3])
        c.set(sx + 1, 13, wood[1])
        c.set(sx, 14, wood[2])
        c.set(sx + 1, 14, dw[1])

    F0, F1, F2, F3, F4, F5, F6 = fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]
    G2, G3, G4, M4 = grn[2], grn[3], grn[4], moss[4]
    _ = CLEAR

    # Hand-sculpted 32x13 multi-cluster 3/4 boxwood grid (6 interlocking mounds, ~38% top plane)
    grid: list[list[RGBA]] = [
        # y=0: protruding clipped leaf tips
        [_, _, _, _, F2, F3, _, _, _, _, F2, F2, _, _, _, _, _, F2, F3, _, _, _, _, F2, F1, _, _, _, _, _, _, _],
        # y=1: scalloped upper silhouette
        [_, _, F2, F4, F5, F6, F4, F2, F3, F4, F5, F6, F4, F2, F3, F5, F4, F5, F6, F4, F2, F3, F4, F5, F4, F2, F3, F2, F1, _, _, _],
        # y=2: sunlit 3/4 top deck - upper cluster row
        [_, F2, F5, F6, F6, F5, F4, F5, F6, F5, F6, F5, F4, F4, F5, F6, F5, F6, F5, F4, F4, F5, F6, F5, F4, F4, F5, F4, F2, F1, _, _],
        # y=3: sunlit 3/4 top deck - dappled pockets & moss-lime tufts
        [_, F3, F6, F5, F4, F3, F5, F6, M4, F4, F3, F5, F6, F5, F4, F3, F5, M4, F4, F3, F5, F5, F4, F3, F5, F4, F3, F4, F3, F1, _, _],
        # y=4: mid-top boxwood clusters + left protruding twig
        [F2, F4, F5, F4, F5, F6, F5, F4, F3, F5, F6, F5, F4, F3, F5, F6, F5, F4, F3, F5, F6, F4, F4, F5, F5, F4, F3, F4, F3, F2, F1, _],
        # y=5: crisp sunlit 3/4 front-top brow (~38% top plane!)
        [F2, F5, F6, F6, F5, F4, F6, F6, F5, F4, F6, F5, F5, F4, F5, F6, F5, F4, F5, F6, F5, F4, F5, F5, F4, F3, F4, F4, F3, F2, F0, _],
        # y=6: 3/4 brow overhang ridge with tuck notches between mounds
        [F1, F4, F5, F4, F2, F3, F5, F4, F2, F4, F5, F4, F2, F3, F5, F4, F3, F2, F4, F5, F4, F2, F3, F4, F3, F1, F3, F3, F2, F1, F0, _],
        # y=7: upper shaded vertical leaf wall (distinct 3-4px leaf clusters)
        [F1, F3, F4, F3, F1, F4, F4, F3, F1, F3, F4, F3, F1, F3, F4, G3, F2, F1, F3, F4, F3, F1, F3, F4, F2, F1, F2, F3, F2, F1, F0, _],
        # y=8: mid vertical wall with deep F1 crevices & cool G2/G3 leaf bellies
        [F1, F4, G4, F2, F2, F3, G3, F2, F1, F2, G3, F2, F2, F3, G3, F2, F1, F2, F3, G2, F2, F1, F2, F3, F2, F1, F2, F2, F1, F1, F0, _],
        # y=9: lower-mid overlapping leaf pockets
        [_, F1, F3, F2, F1, F3, F4, F2, F1, F3, F3, F1, F2, F3, F2, F1, F2, F3, F3, F2, F1, F2, F3, F2, F1, F2, F3, F1, F1, F0, _, _],
        # y=10: deep shaded lower foliage pockets
        [_, F0, F1, F2, F1, F2, F3, F1, F0, F1, F2, F1, F1, F2, F2, F0, F1, F2, F2, F1, F0, F1, F2, F1, F0, F1, F2, F1, F0, F0, _, _],
        # y=11: scalloped bottom leaf skirt overhanging woody stems
        [_, _, F0, F1, F0, F1, F2, F1, F0, F1, F1, F0, F1, F2, F1, F0, F1, F1, F0, F1, F0, F1, F1, F0, F0, F1, F1, F0, F0, _, _, _],
        # y=12: overhanging leaf tips between stems
        [_, _, F0, _, _, F1, F0, _, _, _, F1, F0, F1, F0, _, _, _, F1, F0, _, _, _, F1, F0, _, _, _, F0, _, _, _, _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    return c.save("mc-ogv2-prop-hedge-a.png")


# =============================================================================
# 8. mc-ogv2-prop-hedge-b.png (32x16) - Horizontal 3/4 Flowering Urban Hedge B
# =============================================================================
def gen_hedge_b() -> Path:
    c = Canvas(32, 16)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    pnk, wht, crm = R["pink"], R["white"], R["cream"]
    wood, dw = R["wood"], R["darkwood"]

    # Ground contact shadow (distinct 3-billow footprint)
    for x in range(2, 31):
        c.shadow(x, 14, inner=(x <= 29))
    for x in range(4, 30):
        if x not in (11, 21):
            c.shadow(x, 15, inner=False)
    for y in range(9, 15):
        c.shadow(30, y, inner=(y >= 11))
        if y >= 11:
            c.shadow(31, y, inner=False)

    # Under-skirt cavity & 4 differently spaced woody stems (x=5, 12, 19, 25)
    c.rect(2, 12, 28, 13, fol[0])
    for sx in (5, 12, 19, 25):
        c.set(sx, 12, wood[3])
        c.set(sx, 13, wood[4] if sx < 18 else wood[3])
        c.set(sx + 1, 13, wood[1])
        c.set(sx, 14, wood[2])

    F0, F1, F2, F3, F4, F5, F6 = fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]
    G2, G3, M3, M4, M5 = grn[2], grn[3], moss[3], moss[4], moss[5]
    _ = CLEAR

    # Distinct 3-billow flowering shrub silhouette (dips at x=10 and x=21, fuller rounded ends)
    grid: list[list[RGBA]] = [
        # y=0: distinct 3-crest leaf tufts
        [_, _, _, F2, F3, F2, _, _, _, _, _, _, F2, F3, F4, F2, _, _, _, _, _, _, _, F2, F3, F2, _, _, _, _, _, _],
        # y=1: undulating 3-mound upper silhouette
        [_, F2, F4, F5, F6, F5, F4, F2, _, F2, F3, F5, F6, F6, F5, F4, F3, F2, _, F2, F3, F4, F5, F6, F5, F4, F3, F2, F1, _, _, _],
        # y=2: sunlit top plane with warm moss-green tufts
        [_, F3, F6, M5, F5, F4, F5, F4, F2, F4, F5, F6, M4, F5, F4, F5, F4, F3, F2, F4, F5, F6, M4, F5, F4, F4, F5, F3, F2, F1, _, _],
        # y=3: rich top deck clusters
        [F2, F4, F5, F4, F3, F5, F6, F5, F3, F5, M4, F5, F4, F3, F5, F6, F5, F4, F3, F5, F5, F4, F3, F5, F5, F4, F3, F4, F3, F2, _, _],
        # y=4: broad billowing mid-top plane
        [F2, F5, F6, F5, F5, M4, F5, F4, F4, F5, F6, F5, F5, F6, F5, F4, F5, F4, F4, F5, M4, F5, F5, F4, F4, F5, F4, F3, F2, F1, F0, _],
        # y=5: undulating 3/4 sunlit front brow
        [F1, F4, F5, F6, F5, F4, F5, F5, F3, F4, F6, F6, F5, F4, F6, F5, F4, F3, F3, F5, F6, F5, F4, F5, F4, F4, F3, F3, F2, F1, F0, _],
        # y=6: scalloped brow overhang
        [F1, F3, F4, F5, F3, F2, F4, F4, F2, F3, F5, F4, F3, F2, F4, F5, F3, F2, F2, F4, F5, F4, F2, F4, F3, F2, F3, F2, F1, F1, F0, _],
        # y=7: upper front foliage wall
        [F0, F2, F3, M3, F2, F1, F3, F4, F2, F1, F3, F4, G3, F1, F3, F4, F2, F1, F2, F3, M3, F3, F1, F3, F3, F1, F2, F3, F2, F0, _, _],
        # y=8: mid front foliage wall
        [_, F1, F3, F3, F2, F2, F3, G2, F1, F1, F2, F3, F2, F2, F3, G2, F2, F1, F1, F2, F3, F2, F2, F2, G2, F1, F2, F2, F1, F0, _, _],
        # y=9: lower-mid pockets
        [_, F1, F2, F3, F1, F2, F3, F2, F1, F0, F1, F3, F2, F1, F2, F3, F1, F0, F1, F2, F3, F1, F1, F2, F2, F1, F1, F2, F1, F0, _, _],
        # y=10: deep lower foliage pockets
        [_, F0, F1, F2, F1, F1, F2, F1, F0, _, F0, F1, F2, F1, F1, F2, F1, F0, F0, F1, F2, F1, F0, F1, F2, F0, F1, F1, F0, _, _, _],
        # y=11: distinct 3-scallop bottom skirt
        [_, _, F0, F1, F1, F0, F1, F1, F0, _, _, F0, F1, F1, F0, F1, F0, _, _, F0, F1, F1, F0, F1, F1, F0, F0, F1, _, _, _, _],
        # y=12: overhanging leaf tips
        [_, _, _, F0, F1, _, _, F0, _, _, _, _, _, F1, F0, _, _, _, _, _, F0, F1, _, _, F0, _, _, _, _, _, _, _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    # Dainty pale cream & blush-pink blossom clusters nestled into top & front brow!
    blossoms = [
        # (x, y) 2-3px flower clusters: sunlit cream/white center + pink[5]/pink[4]/pink[3] petals
        (4, 2, wht[6]), (5, 2, pnk[5]), (4, 3, pnk[4]),
        (7, 5, crm[6]), (8, 5, pnk[4]),
        (12, 2, pnk[5]), (13, 2, wht[6]), (13, 3, pnk[3]),
        (16, 4, wht[6]), (17, 4, pnk[5]), (16, 5, pnk[4]),
        (11, 6, pnk[5]), (12, 6, pnk[3]),
        (21, 3, crm[6]), (22, 3, pnk[5]), (22, 4, pnk[3]),
        (25, 2, wht[6]), (26, 2, pnk[4]),
        (24, 6, pnk[5]), (25, 6, pnk[3]),
        (3, 7, pnk[4]), (19, 7, pnk[5]), (20, 7, pnk[3]),
        # Two tiny fallen petals on the ground shadow
        (9, 14, pnk[5]), (22, 14, crm[5]),
    ]
    for bx, by, bcol in blossoms:
        c.set(bx, by, bcol)

    return c.save("mc-ogv2-prop-hedge-b.png")


# =============================================================================
# 9. mc-ogv2-prop-hedge-v-a.png (16x32) - Vertical 3/4 Trimmed Boxwood Hedge A
# =============================================================================
def gen_hedge_v_a() -> Path:
    c = Canvas(16, 32)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    wood, dw = R["wood"], R["darkwood"]

    # Right-side east cast shadow (x=13..15, y=3..30) & south contact shadow (y=29..31)
    for y in range(3, 30):
        c.shadow(13, y, inner=True)
        c.shadow(14, y, inner=(y >= 6 and y % 5 != 0))
        if y >= 8 and (y % 3 != 0):
            c.shadow(15, y, inner=False)
    for x in range(2, 15):
        c.shadow(x, 29, inner=(x <= 13))
        c.shadow(x, 30, inner=(3 <= x <= 12))
    for x in range(3, 13):
        if x != 8:
            c.shadow(x, 31, inner=False)

    # Woody boxwood stems at south base (y=27..29)
    c.rect(2, 27, 11, 28, fol[0])
    for sx in (3, 7, 10):
        c.set(sx, 28, wood[4] if sx < 9 else wood[3])
        c.set(sx + 1, 28, wood[1])
        c.set(sx, 29, wood[2])
        c.set(sx + 1, 29, dw[1])

    F0, F1, F2, F3, F4, F5, F6 = fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]
    G2, G3, M4 = grn[2], grn[3], moss[4]
    _ = CLEAR

    # 16x29 vertical 3/4 boxwood hedge:
    #   - 4 interlocking shrub swells along north-south (subtle waist notches at y=7, 13, 19)
    #   - Crisp sunlit left/center top ridge (x=2..9, y=1..21) + shaded right side wall (x=10..13)
    #   - Crisp south brow (y=21..22) overhanging shaded south front wall (y=23..28)!
    grid: list[list[RGBA]] = [
        # y=0: north clipped leaf tips
        [_, _, _, _, F2, F3, _, _, F2, F1, _, _, _, _, _, _],
        # y=1: north crown curve
        [_, _, F2, F4, F5, F6, F4, F3, F4, F3, F2, F1, _, _, _, _],
        # y=2: swell 1 top
        [_, F2, F5, F6, F6, F5, F4, F5, F4, F3, F2, F1, F0, _, _, _],
        # y=3
        [_, F3, F6, F5, M4, F4, F5, F6, F4, F3, F2, F2, F1, F0, _, _],
        # y=4: protruding twig left & right
        [F2, F4, F5, F6, F5, F3, F4, F5, F4, F2, F3, F2, F1, F0, _, _],
        # y=5
        [F2, F5, F6, F5, F4, F5, F6, F5, F3, F3, F2, F1, F1, F0, _, _],
        # y=6
        [_, F3, F5, F4, F3, F5, F5, F4, F3, F2, F2, F1, F0, _, _, _],
        # y=7: waist notch 1 between bush swells 1 & 2
        [_, F2, F4, F5, F4, F3, F4, F3, F2, F2, F1, F1, F0, _, _, _],
        # y=8: swell 2
        [_, F3, F5, F6, F6, F5, F4, F5, F4, F3, F2, F2, F1, F0, _, _],
        # y=9
        [F2, F4, F6, M4, F5, F4, F5, F6, F4, F3, G2, F2, F1, F0, _, _],
        # y=10
        [F2, F5, F5, F4, F5, F6, F5, F4, F3, F3, F2, F1, F1, F0, _, _],
        # y=11
        [_, F3, F6, F5, F4, F5, F4, F3, F4, F3, F2, F2, F1, F0, _, _],
        # y=12
        [_, F3, F5, F4, F3, F4, F5, F4, F3, F2, F2, F1, F0, _, _, _],
        # y=13: waist notch 2 between swells 2 & 3
        [_, F2, F4, F5, F4, F3, F4, F3, F2, F2, F1, F1, F0, _, _, _],
        # y=14: swell 3
        [_, F3, F5, F6, F6, F5, F4, F5, F4, F3, F2, F2, F1, F0, _, _],
        # y=15
        [F2, F4, F6, F5, M4, F4, F5, F5, F4, F3, G2, F2, F1, F0, _, _],
        # y=16
        [F1, F5, F5, F4, F5, F6, F5, F4, F3, F3, F2, F1, F1, F0, _, _],
        # y=17
        [_, F3, F5, F6, F5, F4, F4, F5, F4, F3, F2, F2, F1, F0, _, _],
        # y=18
        [_, F2, F4, F5, F4, F3, F4, F4, F3, F2, F2, F1, F0, _, _, _],
        # y=19: waist notch 3 before south front mound
        [_, F2, F4, F4, F5, F4, F3, F4, F3, F2, F1, F1, F0, _, _, _],
        # y=20: swell 4 (south crown top)
        [F2, F4, F5, F6, F6, F5, M4, F5, F4, F3, F3, F2, F1, F0, _, _],
        # y=21: crisp sunlit south-top brow!
        [F2, F5, F6, F6, F5, F4, F6, F6, F5, F4, F3, F2, F1, F0, _, _],
        # y=22: 3/4 south brow overhang transition
        [F1, F4, F5, F4, F2, F4, F5, F4, F2, F3, F3, F2, F1, F0, _, _],
        # y=23: shaded south vertical face - upper cluster row
        [F1, F3, F4, F3, F1, F3, F4, G3, F1, F3, F2, F1, F1, F0, _, _],
        # y=24: shaded south vertical face - mid pockets
        [F0, F2, G3, F2, F2, F3, G2, F2, F1, F2, F3, F1, F0, _, _, _],
        # y=25: lower-mid south clusters
        [_, F1, F3, F2, F1, F2, F3, F2, F1, F2, F2, F1, F0, _, _, _],
        # y=26: deep shaded south foliage pockets
        [_, F0, F1, F2, F1, F1, F2, F1, F0, F1, F2, F0, F0, _, _, _],
        # y=27: scalloped south leaf skirt overhanging stems
        [_, _, F0, F1, F0, F1, F2, F1, F0, F1, F1, F0, _, _, _, _],
        # y=28: leaf tips between stems
        [_, _, F0, _, _, F1, F0, _, _, F0, _, _, _, _, _, _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    return c.save("mc-ogv2-prop-hedge-v-a.png")


# =============================================================================
# 10. mc-ogv2-prop-hedge-v-b.png (16x32) - Vertical 3/4 Flowering Hedge B
# =============================================================================
def gen_hedge_v_b() -> Path:
    c = Canvas(16, 32)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    pnk, wht, crm = R["pink"], R["white"], R["cream"]
    wood, dw = R["wood"], R["darkwood"]

    # Right-side east cast shadow & south contact shadow (3-billow contour)
    for y in range(3, 30):
        c.shadow(13, y, inner=True)
        if y not in (9, 18):
            c.shadow(14, y, inner=(y >= 5))
        if y >= 7 and y not in (9, 10, 18, 19):
            c.shadow(15, y, inner=False)
    for x in range(2, 15):
        c.shadow(x, 29, inner=(x <= 13))
        c.shadow(x, 30, inner=(3 <= x <= 12))
    for x in range(4, 12):
        c.shadow(x, 31, inner=False)

    # Woody stems at shifted positions (x=4, 9)
    c.rect(2, 27, 11, 28, fol[0])
    for sx in (4, 9):
        c.set(sx, 28, wood[4] if sx == 4 else wood[3])
        c.set(sx + 1, 28, wood[1])
        c.set(sx, 29, wood[2])
        c.set(sx + 1, 29, dw[1])

    F0, F1, F2, F3, F4, F5, F6 = fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]
    G2, G3, M3, M4, M5 = grn[2], grn[3], moss[3], moss[4], moss[5]
    _ = CLEAR

    # Distinct 3-billow vertical shrub rhythm (deeper waist indents at y=9 and y=18!)
    grid: list[list[RGBA]] = [
        # y=0: rounded north billow tips
        [_, _, _, F2, F3, F4, F2, _, _, _, _, _, _, _, _, _],
        # y=1
        [_, _, F2, F5, F6, M5, F5, F4, F3, F2, F1, _, _, _, _, _],
        # y=2: billow 1 (y=1..8)
        [_, F2, F5, F6, M4, F5, F4, F5, F4, F3, F2, F1, _, _, _, _],
        # y=3
        [F2, F4, F6, F5, F4, F5, F6, F5, F4, F3, F2, F2, F1, _, _, _],
        # y=4
        [F2, F5, M4, F5, F6, F5, F4, F5, F4, F3, G2, F2, F1, F0, _, _],
        # y=5
        [F1, F4, F6, F5, F4, F3, F5, F5, F4, F3, F2, F1, F1, F0, _, _],
        # y=6
        [_, F3, F5, F5, F4, F5, M4, F4, F3, F3, F2, F2, F1, F0, _, _],
        # y=7
        [_, F3, F4, F5, F4, F4, F3, F4, F3, F2, F2, F1, F0, _, _, _],
        # y=8
        [_, F2, F4, F4, F3, F4, F4, F3, F2, F2, F1, F1, F0, _, _, _],
        # y=9: pronounced waist indent 1!
        [_, _, F2, F4, F5, F4, F3, F3, F2, F1, F1, F0, _, _, _, _],
        # y=10: billow 2 (y=10..17) swells wider
        [_, F2, F4, F6, M5, F5, F4, F5, F4, F3, F2, F1, F0, _, _, _],
        # y=11
        [F2, F4, F6, F5, F4, F5, F6, F5, F4, F3, F2, F2, F1, F0, _, _],
        # y=12
        [F2, F5, M4, F5, F6, F5, F4, M4, F4, F3, G2, F2, F1, F0, _, _],
        # y=13
        [F1, F5, F6, F5, F4, F3, F5, F5, F4, F3, F2, F2, F1, F0, _, _],
        # y=14
        [_, F3, F5, F4, F5, M4, F5, F4, F3, F3, F2, F1, F1, F0, _, _],
        # y=15
        [_, F3, F5, F5, F4, F4, F3, F4, F3, F2, F2, F1, F0, _, _, _],
        # y=16
        [_, F2, F4, F5, F4, F3, F4, F3, F2, F2, F1, F1, F0, _, _, _],
        # y=17: pronounced waist indent 2!
        [_, _, F2, F4, F4, F5, F3, F3, F2, F1, F1, F0, _, _, _, _],
        # y=18: billow 3 (y=18..28, lush flowering south crown + front wall)
        [_, F2, F4, F5, F6, F5, F4, F5, F4, F3, F2, F1, F0, _, _, _],
        # y=19
        [F2, F4, F6, M5, F5, F4, F5, F6, F4, F3, F2, F2, F1, F0, _, _],
        # y=20
        [F2, F5, F6, F5, M4, F6, F5, F4, F5, F4, F3, F2, F1, F0, _, _],
        # y=21: sunlit south-top brow
        [F1, F4, F6, F5, F5, F4, F6, F5, F4, F3, F3, F2, F1, F0, _, _],
        # y=22: scalloped south brow overhang
        [F1, F3, F5, F4, F2, F4, F5, F4, F2, F3, F2, F1, F1, F0, _, _],
        # y=23: shaded south vertical face
        [F0, F2, M3, F3, F1, F3, F4, G3, F1, F2, F3, F1, F0, _, _, _],
        # y=24
        [_, F1, F3, F2, F2, F3, G2, F2, F1, F2, F2, F1, F0, _, _, _],
        # y=25
        [_, F1, F2, F3, F1, F2, F3, F2, F1, F1, F2, F1, F0, _, _, _],
        # y=26
        [_, F0, F1, F2, F1, F1, F2, F1, F0, F1, F1, F0, _, _, _, _],
        # y=27: scalloped bottom skirt
        [_, _, F0, F1, F1, F0, F1, F2, F1, F0, F1, F0, _, _, _, _],
        # y=28
        [_, _, _, F0, _, _, F0, F1, _, _, _, _, _, _, _, _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    # Dainty cream-white & sakura-pink blossom flecks along vertical ridge & south brow!
    blossoms = [
        (4, 3, wht[6]), (5, 3, pnk[5]), (4, 4, pnk[4]),
        (7, 6, crm[6]), (8, 6, pnk[4]),
        (3, 11, pnk[5]), (4, 11, wht[6]), (4, 12, pnk[3]),
        (7, 13, wht[6]), (8, 13, pnk[5]), (7, 14, pnk[4]),
        (4, 19, crm[6]), (5, 19, pnk[5]), (5, 20, pnk[3]),
        (8, 20, wht[6]), (9, 20, pnk[4]),
        (3, 22, pnk[5]), (4, 22, pnk[3]),
        (7, 23, pnk[4]),
        # Fallen petal fleck on south ground shadow
        (7, 30, pnk[5]),
    ]
    for bx, by, bcol in blossoms:
        c.set(bx, by, bcol)

    return c.save("mc-ogv2-prop-hedge-v-b.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    outputs = [
        gen_blossom_a(),
        gen_blossom_b(),
        gen_ginkgo_a(),
        gen_ginkgo_b(),
        gen_street_tree_a(),
        gen_street_tree_b(),
        gen_hedge_a(),
        gen_hedge_b(),
        gen_hedge_v_a(),
        gen_hedge_v_b(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
