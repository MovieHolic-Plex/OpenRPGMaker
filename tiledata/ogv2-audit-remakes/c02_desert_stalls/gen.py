#!/usr/bin/env python3
"""1-pass Carbon Medium generator for 7 Gold-standard 3/4 desert_east objects.

Outputs to: tiledata/ogv2-audit-remakes/c02_desert_stalls/pieces/<id>.png
Strictly uses locked palette `harness/object-gen-v2/palettes/fable-city.json`,
binary alpha (0 or 255), and zero #000000 pixels.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / name
        self.im.save(out, "PNG")
        return out


def draw_ground_shadow_32(c: Canvas, x0: int = 2, x1: int = 30, extra_right: bool = True) -> None:
    """Two-step opaque bottom-right ground shadow (upper-left light source)."""
    sh_core = R["ink"][0]
    sh_rim = R["pavement"][0]
    c.hline(x0 + 1, x1 - 1, 31, sh_rim)
    c.hline(x0 + 2, x1 - 2, 31, sh_core)
    c.hline(x0, x1, 30, sh_rim)
    c.hline(x0 + 1, x1 - 1, 30, sh_core)
    c.hline(x0, x1, 29, sh_core)
    if extra_right:
        c.set(31, 29, sh_rim)
        c.set(31, 30, sh_rim)
        c.set(30, 28, sh_rim)


def draw_ridge_beam(c: Canvas, pole_ramp: str = "cedar", finial_ramp: str = "yellow") -> None:
    """Rear 3/4 ridge crossbeam at y=1..2 with carved/brass end finials."""
    pr = R[pole_ramp]
    fr = R[finial_ramp]
    # Finials at x=3, 28
    c.set(3, 1, fr[4])
    c.set(3, 2, fr[2])
    c.set(28, 1, fr[3])
    c.set(28, 2, fr[1])
    # Sunlit top edge y=1, shaded underside y=2
    for x in range(4, 28):
        c.set(x, 1, pr[5] if x < 16 else pr[4])
        c.set(x, 2, pr[2] if x < 18 else pr[1])
    # Rafter tie knots
    for kx in (5, 11, 16, 20, 26):
        c.set(kx, 1, pr[3])
        c.set(kx, 2, pr[0])


def canopy_bounds(y: int) -> tuple[int, int]:
    """Trapezoidal 3/4 flare from rear ridge (y=2: 4..27) to front eave (y=10: 2..29)."""
    if y <= 3:
        return 4, 27
    if y <= 6:
        return 3, 28
    return 2, 29


def draw_sloped_striped_canopy(
    c: Canvas,
    ramp_a: list[tuple[int, int, int, int]],
    ramp_b: list[tuple[int, int, int, int]],
    *,
    num_stripes: int = 7,
    valance_style: str = "scallop",
    trim_ramp: list[tuple[int, int, int, int]] | None = None,
) -> None:
    """True 3/4 pitched cloth awning (y=2..13, ~38% height) with perspective flare,
    draped catenary sag between rafters, sunlit upper-left slope, and scalloped valance.
    """
    # Sloped top fabric plane y=2..10
    for y in range(2, 11):
        lx, rx = canopy_bounds(y)
        span = max(1, rx - lx)
        t_v = (y - 2) / 8.0  # 0.0 at ridge -> 1.0 at front eave
        for x in range(lx, rx + 1):
            u = (x - lx) / span  # 0..1 across width, naturally flares in 3/4!
            stripe_f = u * num_stripes
            stripe_idx = min(num_stripes - 1, int(stripe_f))
            in_stripe = stripe_f - stripe_idx  # 0..1 within stripe

            # Draped catenary sag: middle of each stripe dips slightly in shade
            sag = 1.0 - abs(in_stripe - 0.5) * 2.0  # 0 at seam, 1 at center
            rmp = ramp_a if (stripe_idx % 2 == 0) else ramp_b
            max_i = len(rmp) - 1

            # Side outline on leftmost & rightmost pixel
            if x == lx or x == rx:
                c.set(x, y, rmp[0])
                continue

            # Lighting: upper-left bright, gentle rolloff toward front eave, crisp eave fold at y=10
            sun_bias = 0.55 if u < 0.48 else (0.15 if u < 0.78 else -0.25)
            slope_light = (1.0 - t_v * 0.65) + sun_bias * 0.45 - sag * 0.18
            if y == 2:
                # Slight ridge gather crease
                tone = max_i - 2 if u < 0.6 else max_i - 3
            elif y == 10:
                # Front eave fold catches upward/forward bounce highlight above valance
                tone = max_i - 1 if u < 0.65 else max_i - 2
            elif y == 9:
                # Pre-eave catenary trough crease
                tone = max_i - 3 if u < 0.6 else max_i - 4
            else:
                tone = round(1.4 + slope_light * (max_i - 1.6))

            # Subtle stitched seam line between stripes
            if in_stripe < 0.09 and y in (4, 6, 8):
                tone -= 1

            tone = max(1, min(max_i, tone))
            c.set(x, y, rmp[tone])

    # Optional decorative woven border band at y=8..9
    if trim_ramp is not None:
        lx, rx = canopy_bounds(9)
        for x in range(lx + 1, rx):
            if (x + 1) % 3 == 0:
                c.set(x, 8, trim_ramp[min(len(trim_ramp) - 1, 4)])
                c.set(x, 9, trim_ramp[2])
            elif (x % 2 == 0):
                c.set(x, 9, trim_ramp[3])

    # Vertical front valance y=11..13 (shaded 1-2 steps darker than sloped roof)
    lx, rx = 2, 29
    span = rx - lx
    for x in range(lx, rx + 1):
        u = (x - lx) / span
        stripe_idx = min(num_stripes - 1, int(u * num_stripes))
        rmp = ramp_a if (stripe_idx % 2 == 0) else ramp_b
        if x == lx or x == rx:
            c.set(x, 11, rmp[0])
            c.set(x, 12, rmp[0])
            continue

        v_mid = rmp[min(len(rmp) - 1, 2 if u < 0.6 else 1)]
        v_dark = rmp[1]
        v_out = rmp[0]
        c.set(x, 11, v_mid)

        if valance_style == "scallop":
            # 4px-wide rounded scallops
            phase = (x - 2) % 4
            if phase in (1, 2):
                c.set(x, 12, v_dark)
                c.set(x, 13, v_out if trim_ramp is None else trim_ramp[3])
            else:
                c.set(x, 12, v_out)
        elif valance_style == "pennant":
            # Pointed triangular bazaar pennants
            phase = (x - 2) % 4
            if phase == 2:
                c.set(x, 12, v_dark)
                c.set(x, 13, trim_ramp[4] if trim_ramp else v_out)
            elif phase in (1, 3):
                c.set(x, 12, v_out)
            else:
                c.set(x, 11, v_out)
        elif valance_style == "tassel":
            c.set(x, 12, v_dark if (x % 2 == 0) else v_out)
            if (x - 3) % 4 == 0:
                c.set(x, 13, (trim_ramp or R["yellow"])[4])


def draw_posts_and_recess(
    c: Canvas,
    post_ramp: str = "wood",
    recess_y1: int = 18,
) -> None:
    """Recessed dark 3/4 stall interior (y=12..recess_y1) + front & rear timber posts."""
    pr = R[post_ramp]
    dw = R["darkwood"]
    ink = R["ink"]

    # Deep shaded interior backplane under awning
    for y in range(12, recess_y1 + 1):
        for x in range(4, 28):
            if c.px[x, y][3] == 0:
                c.set(x, y, ink[0] if y <= 14 else (dw[0] if y <= 16 else dw[1]))

    # Rear timber posts dimly visible at x=6, x=25
    for y in range(13, recess_y1 + 1):
        if c.px[6, y][3] == 255 and y >= 14:
            c.set(6, y, dw[2])
        if c.px[25, y][3] == 255 and y >= 14:
            c.set(25, y, dw[1])

    # Sturdy front timber posts at x=3..4 and x=27..28 (y=12..29)
    for y in range(12, 30):
        in_eave_shadow = y <= 14
        # Left post
        if c.px[3, y][3] == 0 or y >= 14:
            c.set(3, y, pr[2] if in_eave_shadow else pr[5])
            c.set(4, y, pr[0] if in_eave_shadow else pr[2])
        # Right post
        if c.px[27, y][3] == 0 or y >= 14:
            c.set(27, y, pr[1] if in_eave_shadow else pr[4])
            c.set(28, y, pr[0] if in_eave_shadow else pr[1])

    # Stone/wood post plinth bases at y=29..30
    st = R["stone"]
    c.hline(2, 5, 29, st[2])
    c.set(2, 29, st[3])
    c.hline(26, 29, 29, st[1])
    c.set(26, 29, st[2])


def draw_counter_box(
    c: Canvas,
    top_ramp: str = "cedar",
    front_ramp: str = "wood",
    top_y0: int = 18,
    top_y1: int = 22,
) -> None:
    """3/4 wooden counter with visible 5px-deep horizontal top plane + carved front apron."""
    tr = R[top_ramp]
    fr = R[front_ramp]
    dw = R["darkwood"]

    # Counter top surface (y=top_y0..top_y1)
    for y in range(top_y0, top_y1 + 1):
        t = (y - top_y0) / max(1, top_y1 - top_y0)
        base = tr[3] if t < 0.4 else (tr[4] if t < 0.85 else tr[5])
        for x in range(4, 28):
            shade = base
            if x in (4, 27):
                shade = tr[1]
            elif x > 22:
                shade = tr[3]
            elif (x in (10, 16, 22)) and y < top_y1:
                # Subtle 3/4 plank joint lines
                shade = tr[2]
            c.set(x, y, shade)

    # Front lip bevel at top_y1 + 1 and under-lip shadow at top_y1 + 2
    lip_y = top_y1 + 1
    c.hline(3, 28, lip_y, tr[5])
    c.set(3, lip_y, tr[2])
    c.set(28, lip_y, tr[1])
    for x in range(20, 28):
        c.set(x, lip_y, tr[4])

    c.hline(4, 27, lip_y + 1, dw[1])

    # Vertical wooden apron with 3 recessed panels (y=lip_y+2 .. 29)
    for y in range(lip_y + 2, 30):
        for x in range(4, 28):
            if y == 29:
                c.set(x, y, dw[1])
            elif x in (4, 11, 12, 19, 20, 27):
                c.set(x, y, fr[3] if x in (4, 12, 20) else fr[1])
            else:
                # Recessed panel interior
                c.set(x, y, fr[2] if y < 28 else fr[1])
                if y == lip_y + 2:
                    c.set(x, y, dw[2])


# ============================================================================
# 1. de-ogv2-stall-lantern.png (32x32)
# Deep indigo & saffron draped canopy, hanging glowing amber pierced-brass
# lanterns under eave, dark cedar counter holding ornate oil lamps & glass lanterns.
# ============================================================================
def gen_stall_lantern() -> Path:
    c = Canvas(32, 32)
    draw_ground_shadow_32(c)
    draw_ridge_beam(c, "wood", "yellow")
    draw_sloped_striped_canopy(
        c,
        R["navy"],
        R["yellow"],
        num_stripes=7,
        valance_style="tassel",
        trim_ramp=R["orange"],
    )
    draw_posts_and_recess(c, post_ramp="wood", recess_y1=18)
    draw_counter_box(c, top_ramp="wood", front_ramp="darkwood", top_y0=18, top_y1=22)

    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    dw = R["darkwood"]
    wd = R["wood"]

    # Warm carved brass medallions on the dark cedar front panels
    for px in (8, 16, 23):
        c.set(px, 26, og[3])
        c.set(px + 1, 26, yl[3])
        c.set(px, 27, og[1])
        c.set(px + 1, 27, og[2])

    # Side bracket star lantern hanging off left post (x=1..2, y=14..18)
    c.hline(1, 3, 14, dw[2])
    c.set(1, 15, og[2])
    c.set(1, 16, yl[5])
    c.set(2, 16, og[4])
    c.set(1, 17, og[3])

    # 4 Hanging pierced-brass amber lanterns under eave at staggered heights!
    hang_specs = [
        (7, 13, 17),
        (12, 12, 16),
        (19, 13, 17),
        (24, 12, 16),
    ]
    for lx, cy0, cy1 in hang_specs:
        # Chain
        c.set(lx, cy0, og[2])
        # Pierced brass dome cap
        c.hline(lx - 1, lx + 1, cy0 + 1, og[3])
        c.set(lx, cy0 + 1, yl[4])
        # Glowing amber core + warm glass edge
        c.set(lx - 1, cy0 + 2, og[4])
        c.set(lx, cy0 + 2, yl[5])
        c.set(lx + 1, cy0 + 2, og[3])
        if cy1 - cy0 >= 4:
            c.set(lx - 1, cy0 + 3, og[3])
            c.set(lx, cy0 + 3, yl[4])
            c.set(lx + 1, cy0 + 3, og[2])
        # Brass finial bottom
        c.set(lx, cy1, og[1])

    # Countertop lamps & glass lanterns (y=16..22) with warm light pools on wood
    # 1) Left ornate genie oil lamp (x=6..9, y=19..21)
    c.hline(6, 9, 22, wd[5])  # warm reflection on cedar
    c.set(6, 20, yl[5])  # tiny flame tip
    c.hline(7, 9, 20, yl[4])
    c.set(8, 19, og[3])
    c.hline(7, 9, 21, og[2])
    c.set(10, 20, yl[3])  # curved handle

    # 2) Tall hexagonal teal-glass & brass lantern (x=11..14, y=16..21)
    c.hline(11, 14, 22, wd[5])
    c.hline(12, 13, 16, og[3])
    c.hline(11, 14, 17, og[2])
    c.set(11, 18, tl[3]); c.set(12, 18, yl[5]); c.set(13, 18, tl[4]); c.set(14, 18, tl[1])
    c.set(11, 19, tl[2]); c.set(12, 19, og[4]); c.set(13, 19, tl[3]); c.set(14, 19, tl[0])
    c.hline(11, 14, 20, og[2])
    c.hline(12, 13, 21, dw[1])

    # 3) Pierced round brass lantern (x=16..19, y=17..21)
    c.hline(16, 19, 22, wd[6])
    c.hline(17, 18, 17, yl[3])
    c.set(16, 18, og[3]); c.set(17, 18, yl[5]); c.set(18, 18, yl[4]); c.set(19, 18, og[2])
    c.set(16, 19, og[2]); c.set(17, 19, yl[4]); c.set(18, 19, og[4]); c.set(19, 19, og[1])
    c.hline(17, 18, 20, og[2])
    c.hline(17, 18, 21, dw[0])

    # 4) Cobalt-glass lamp & mini brass oil lamp on right (x=21..26, y=17..21)
    c.hline(21, 23, 17, og[3])
    c.set(21, 18, gl[4]); c.set(22, 18, yl[5]); c.set(23, 18, gl[2])
    c.set(21, 19, gl[3]); c.set(22, 19, og[4]); c.set(23, 19, gl[1])
    c.hline(21, 23, 20, og[1])
    # Small brass lamp at x=24..26
    c.set(24, 20, yl[5])
    c.set(25, 20, yl[4]); c.set(26, 20, og[2])
    c.hline(25, 26, 21, og[1])

    # Foreground tall brass floor lantern standing at bottom-right (x=26..30, y=23..29)
    c.hline(27, 29, 23, og[3])
    c.set(28, 22, yl[4])
    c.hline(26, 30, 24, og[2])
    for y in (25, 26, 27):
        c.set(26, y, og[2])
        c.set(27, y, yl[5] if y < 27 else og[4])
        c.set(28, y, yl[4] if y == 25 else og[4])
        c.set(29, y, og[3] if y == 25 else og[1])
        c.set(30, y, dw[1])
    c.hline(26, 30, 28, og[1])
    c.hline(27, 29, 29, dw[0])

    return c.save("de-ogv2-stall-lantern.png")


# ============================================================================
# 2. de-ogv2-stall-fruit.png (32x32)
# Crimson & cream striped draped awning, slanted wooden display crates brimming
# with dates, pomegranates, figs, and melons in clear 3/4 depth.
# ============================================================================
def gen_stall_fruit() -> Path:
    c = Canvas(32, 32)
    draw_ground_shadow_32(c)
    draw_ridge_beam(c, "cedar", "rooftile")
    draw_sloped_striped_canopy(
        c,
        R["red"],
        R["cream"],
        num_stripes=7,
        valance_style="scallop",
    )
    draw_posts_and_recess(c, post_ramp="cedar", recess_y1=17)

    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    rd = R["red"]
    mp = R["maple"]
    pk = R["pink"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    fl = R["foliage"]
    ms = R["moss"]
    st = R["straw"]

    # Hanging golden date cluster & dried fig garland under left/right eave
    for dy, col in ((13, og[3]), (14, yl[4]), (15, og[4]), (16, og[2])):
        c.set(6, dy, col)
        c.set(7, dy, og[2] if dy > 13 else fl[3])
    for dy, col in ((13, mp[3]), (14, pk[2]), (15, mp[1])):
        c.set(24, dy, col)

    # Slanted 3/4 wooden display table frame (y=16..23) + slatted crate front (y=24..29)
    c.hline(4, 27, 16, cd[2])  # rear crate top rail
    c.hline(3, 28, 23, cd[5])  # sunlit front counter rim
    c.set(3, 23, cd[2]); c.set(28, 23, cd[1])
    c.hline(4, 27, 24, dw[1])

    # Open under-counter shelf (y=25..29) with extra melon crate & pomegranate basket
    c.rect(4, 25, 27, 29, dw[0])
    for px in (4, 27):
        c.vline(px, 25, 29, wd[2])
    # Under-counter wooden crate on left (x=6..14, y=25..29) with 2 reserve melons
    c.rect(6, 27, 14, 29, cd[2])
    c.hline(6, 14, 27, cd[4])
    c.rect(7, 25, 9, 26, fl[4]); c.set(7, 25, fl[5])
    c.rect(11, 25, 13, 26, ms[3]); c.set(11, 25, ms[4])
    # Under-counter woven basket on right (x=17..24, y=25..29) with reserve pomegranates
    c.rect(17, 27, 24, 29, st[2])
    c.hline(17, 24, 27, st[4])
    for x in (18, 20, 22):
        c.set(x, 28, st[1])
    c.set(18, 26, rd[3]); c.set(19, 26, rd[4]); c.set(21, 26, rd[2]); c.set(22, 26, rd[3])

    # 4 slanted 3/4 cedar crates across y=17..22:
    # Dividers at x=4, 10, 16, 21, 27
    for dx in (4, 10, 16, 21, 27):
        for y in range(17, 23):
            c.set(dx, y, cd[4] if dx < 21 else cd[3])

    # Crate 1 (x=5..9, y=17..22): Rich glossy mahogany/amber DATES mounded high
    date_pixels = [
        (6, 17, ch[5]), (7, 17, og[3]), (8, 17, ch[3]),
        (5, 18, ch[4]), (6, 18, og[4]), (7, 18, ch[2]), (8, 18, ch[4]), (9, 18, ch[1]),
        (5, 19, ch[3]), (6, 19, ch[5]), (7, 19, og[3]), (8, 19, ch[2]), (9, 19, ch[1]),
        (5, 20, ch[2]), (6, 20, ch[4]), (7, 20, ch[6]), (8, 20, ch[3]), (9, 20, ch[1]),
        (5, 21, og[3]), (6, 21, ch[2]), (7, 21, ch[4]), (8, 21, ch[2]), (9, 21, dw[2]),
        (5, 22, cd[3]), (6, 22, cd[4]), (7, 22, cd[3]), (8, 22, cd[4]), (9, 22, cd[2]),
    ]
    for x, y, col in date_pixels:
        c.set(x, y, col)

    # Crate 2 (x=11..15, y=16..22): Ruby POMEGRANATES with little calyx crowns & specular dots
    for y in range(17, 22):
        for x in range(11, 16):
            c.set(x, y, rd[1])
    poms = [(12, 17), (14, 17), (11, 19), (13, 19), (15, 19), (12, 21), (14, 21)]
    for px, py in poms:
        c.set(px, py - 1, rd[4])  # crown/top highlight
        c.set(px, py, rd[3])
        if px + 1 <= 15:
            c.set(px + 1, py, rd[2])
        if px == 12 and py == 17:
            c.set(px, py, pk[4])  # bright ruby glint
    c.hline(11, 15, 22, cd[3])

    # Crate 3 (x=17..20, y=17..22): Deep purple-plum FIGS (with 1 split pink-centered fig!)
    for y in range(17, 22):
        for x in range(17, 21):
            c.set(x, y, mp[0])
    fig_pts = [
        (17, 17, pk[2]), (18, 17, mp[2]), (19, 17, pk[1]),
        (17, 18, mp[1]), (18, 18, pk[3]), (19, 18, mp[1]), (20, 18, mp[0]),
        (17, 19, pk[2]), (18, 19, mp[2]), (19, 19, pk[4]), (20, 19, rd[3]),  # split fig ruby flesh!
        (17, 20, mp[1]), (18, 20, pk[1]), (19, 20, rd[4]), (20, 20, mp[1]),
        (17, 21, mp[2]), (18, 21, mp[0]), (19, 21, pk[2]), (20, 21, mp[0]),
    ]
    for x, y, col in fig_pts:
        c.set(x, y, col)
    c.hline(17, 20, 22, cd[3])

    # Crate 4 (x=22..26, y=16..22): Striped desert MELONS (plump 3x3 spheres in 3/4)
    c.rect(22, 17, 26, 21, fl[1])
    # Upper-left melon (22..24, 16..18)
    c.hline(22, 23, 16, ms[4])
    c.set(22, 17, fl[6]); c.set(23, 17, fl[4]); c.set(24, 17, fl[2])
    c.set(22, 18, fl[4]); c.set(23, 18, ms[3]); c.set(24, 18, fl[1])
    # Upper-right honeydew/gold melon (25..26, 17..19)
    c.set(25, 17, yl[4]); c.set(26, 17, yl[2])
    c.set(25, 18, yl[3]); c.set(26, 18, og[2])
    # Front-left striped melon (22..24, 19..21)
    c.set(22, 19, fl[5]); c.set(23, 19, ms[4]); c.set(24, 19, fl[3])
    c.set(22, 20, fl[4]); c.set(23, 20, fl[2]); c.set(24, 20, fl[1])
    c.hline(22, 24, 21, fl[2])
    # Front-right melon (25..26, 19..21)
    c.set(25, 19, ms[4]); c.set(26, 19, fl[3])
    c.set(25, 20, ms[3]); c.set(26, 20, fl[2])
    c.hline(22, 26, 22, cd[2])

    return c.save("de-ogv2-stall-fruit.png")


# ============================================================================
# 3. de-ogv2-stall-fruit-1.png (32x32)
# Turquoise & sand draped cloth canopy, woven palm baskets overflowing with
# oranges, green melons, and grapes on stepped timber counter.
# ============================================================================
def gen_stall_fruit_1() -> Path:
    c = Canvas(32, 32)
    draw_ground_shadow_32(c)
    draw_ridge_beam(c, "floorwood", "yellow")
    draw_sloped_striped_canopy(
        c,
        R["teal"],
        R["straw"],
        num_stripes=6,
        valance_style="pennant",
        trim_ramp=R["cream"],
    )
    draw_posts_and_recess(c, post_ramp="floorwood", recess_y1=18)

    fw = R["floorwood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["straw"]
    cr = R["cream"]
    og = R["orange"]
    yl = R["yellow"]
    gr = R["green"]
    fl = R["foliage"]
    ms = R["moss"]
    nv = R["navy"]
    pk = R["pink"]
    rd = R["red"]

    # Stepped 2-tier timber counter:
    # Rear upper shelf y=16..18, front lower step y=19..23, open timber stand y=24..29
    c.rect(4, 16, 27, 18, fw[3])
    c.hline(4, 27, 18, fw[1])
    c.rect(4, 19, 27, 22, cd[4])
    c.hline(3, 28, 23, cd[5])
    c.set(3, 23, fw[2]); c.set(28, 23, fw[1])
    c.hline(4, 27, 24, dw[1])

    # Open timber stand base (y=25..29) with diagonal crossbars + baskets/melons
    c.rect(5, 25, 26, 29, dw[0])
    c.hline(5, 26, 26, fw[2])

    def draw_palm_basket(bx0: int, bx1: int, by_rim: int) -> None:
        """Woven palm-leaf 3/4 basket body with checkerboard weave."""
        for y in range(by_rim, by_rim + 2):
            for x in range(bx0, bx1 + 1):
                if x == bx0:
                    c.set(x, y, st[3])
                elif x == bx1:
                    c.set(x, y, st[0])
                elif y == by_rim:
                    c.set(x, y, cr[4] if (x % 2 == 0) else st[3])
                else:
                    c.set(x, y, st[2] if ((x + y) % 2 == 0) else st[1])

    # Upper-left palm basket (x=5..11, y=14..18): Bright Valencia ORANGES + green leaves
    draw_palm_basket(5, 11, 17)
    oranges_ul = [
        (6, 15, og[4]), (7, 15, yl[4]), (8, 15, og[3]), (9, 15, fl[4]), (10, 15, og[3]),
        (5, 16, og[3]), (6, 16, og[5]), (7, 16, og[3]), (8, 16, og[4]), (9, 16, og[2]), (10, 16, og[4]), (11, 16, og[1]),
    ]
    for x, y, col in oranges_ul:
        c.set(x, y, col)
    c.hline(7, 9, 14, og[4]); c.set(7, 14, yl[4])

    # Upper-mid palm basket (x=13..19, y=14..18): Netted GREEN MELONS + sliced coral melon half
    draw_palm_basket(13, 19, 17)
    # Whole round green melon (13..16, 14..16)
    c.hline(14, 15, 14, gr[4])
    c.set(13, 15, gr[4]); c.set(14, 15, gr[5]); c.set(15, 15, gr[3]); c.set(16, 15, gr[1])
    c.set(13, 16, gr[3]); c.set(14, 16, gr[2]); c.set(15, 16, gr[3]); c.set(16, 16, gr[1])
    # Sliced melon half showing coral-orange juicy interior (17..19, 15..16)
    c.set(17, 15, og[5]); c.set(18, 15, og[4]); c.set(19, 15, gr[3])
    c.set(17, 16, gr[3]); c.set(18, 16, rd[4]); c.set(19, 16, gr[2])

    # Upper-right palm basket (x=21..26, y=14..18): Purple & muscat GRAPES
    draw_palm_basket(21, 26, 17)
    for x, y, col in [
        (22, 14, nv[3]), (23, 14, pk[2]), (24, 14, ms[5]), (25, 14, fl[5]),
        (21, 15, nv[4]), (22, 15, nv[2]), (23, 15, pk[3]), (24, 15, fl[6]), (25, 15, fl[4]), (26, 15, fl[2]),
        (21, 16, nv[2]), (22, 16, pk[1]), (23, 16, nv[1]), (24, 16, fl[4]), (25, 16, ms[3]), (26, 16, fl[1]),
    ]:
        c.set(x, y, col)

    # Front lower step baskets (y=19..22):
    # Front-left basket (x=5..12): Cascading purple GRAPES draping over front rim (y=22..24)!
    draw_palm_basket(5, 12, 21)
    for x, y, col in [
        (6, 19, nv[4]), (7, 19, pk[3]), (8, 19, nv[2]), (9, 19, ms[5]), (10, 19, fl[5]), (11, 19, fl[3]),
        (5, 20, nv[2]), (6, 20, pk[2]), (7, 20, nv[3]), (8, 20, nv[1]), (9, 20, fl[6]), (10, 20, fl[4]), (11, 20, fl[2]),
        # Cascading grape cluster hanging over counter lip!
        (7, 21, nv[3]), (8, 21, pk[2]),
        (7, 22, pk[3]), (8, 22, nv[2]),
        (8, 23, nv[1]),
    ]:
        c.set(x, y, col)

    # Front-center basket (x=14..20): Overflowing pyramid of ORANGES & lemons
    draw_palm_basket(14, 20, 21)
    for x, y, col in [
        (16, 18, og[5]), (17, 18, og[3]), (18, 18, yl[5]),
        (15, 19, og[4]), (16, 19, og[3]), (17, 19, og[5]), (18, 19, yl[4]), (19, 19, og[2]),
        (14, 20, og[3]), (15, 20, og[5]), (16, 20, og[2]), (17, 20, og[4]), (18, 20, og[3]), (19, 20, yl[3]), (20, 20, og[1]),
    ]:
        c.set(x, y, col)

    # Front-right melon cluster on wood counter (x=22..26, y=19..22)
    c.set(22, 19, gr[4]); c.set(23, 19, gr[5]); c.set(24, 19, gr[2])
    c.set(22, 20, gr[3]); c.set(23, 20, ms[4]); c.set(24, 20, gr[1])
    c.set(25, 20, gr[4]); c.set(26, 20, gr[2])
    c.set(25, 21, gr[3]); c.set(26, 21, gr[1])

    # Foreground floor palm basket of oranges on left (x=2..8, y=25..30) + big watermelons right (x=19..26, y=26..29)
    draw_palm_basket(2, 8, 28)
    c.hline(3, 7, 30, st[1])
    for x, y, col in [
        (4, 26, og[5]), (5, 26, og[4]), (6, 26, fl[4]),
        (3, 27, og[4]), (4, 27, og[3]), (5, 27, og[5]), (6, 27, og[3]), (7, 27, og[2]),
    ]:
        c.set(x, y, col)

    # Stacked floor melons under stand (x=18..25, y=26..29)
    c.rect(18, 27, 21, 29, gr[2]); c.set(18, 27, gr[4]); c.set(19, 27, ms[4]); c.set(19, 28, gr[3])
    c.rect(22, 27, 25, 29, fl[2]); c.set(22, 27, fl[5]); c.set(23, 27, fl[4]); c.set(23, 28, ms[3])

    return c.save("de-ogv2-stall-fruit-1.png")


# ============================================================================
# 4. de-ogv2-stall-pottery.png (32x32)
# Warm ochre & terracotta cloth roof, wooden display table & lower shelf
# stocked with curved clay amphorae, glazed cobalt vases, and wide bowls.
# ============================================================================
def gen_stall_pottery() -> Path:
    c = Canvas(32, 32)
    draw_ground_shadow_32(c)
    draw_ridge_beam(c, "wood", "rooftile")
    draw_sloped_striped_canopy(
        c,
        R["rooftile"],
        R["brick"],
        num_stripes=6,
        valance_style="scallop",
        trim_ramp=R["cream"],
    )
    draw_posts_and_recess(c, post_ramp="wood", recess_y1=18)

    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    br = R["brick"]
    ak = R["aka"]
    rt = R["rooftile"]
    bl = R["blue"]
    cr = R["cream"]
    st = R["straw"]

    # Recessed back shelf plate & small jugs in shade (y=14..17)
    c.hline(7, 24, 16, dw[2])
    # Painted ceramic plate propped at back-center (x=14..17, y=13..15)
    c.hline(15, 16, 13, cr[4])
    c.set(14, 14, cr[4]); c.set(15, 14, bl[3]); c.set(16, 14, cr[5]); c.set(17, 14, cr[2])
    c.hline(15, 16, 15, cr[2])

    # 3/4 wooden display table top (y=18..22) + open lower wooden shelf (y=24..29)
    for y in range(18, 23):
        for x in range(4, 28):
            c.set(x, y, cd[3] if y < 20 else cd[4])
            if x in (4, 27):
                c.set(x, y, wd[2])
    c.hline(3, 28, 23, cd[5])
    c.set(3, 23, wd[2]); c.set(28, 23, wd[1])
    c.hline(4, 27, 24, dw[1])

    # Open lower shelf (y=25..29) with straw lining + clay amphorae
    c.rect(5, 25, 26, 28, dw[0])
    c.hline(4, 27, 29, wd[3])
    c.hline(6, 25, 28, st[2])  # straw cushion on lower shelf

    # Tabletop pottery:
    # 1) Tall curved 2-handled clay AMPHORA on left (x=5..9, y=15..21)
    c.hline(6, 8, 15, br[5])  # flared lip
    c.set(7, 16, br[4])       # narrow neck
    c.set(5, 16, br[3]); c.set(9, 16, br[2])  # twin loop handles!
    c.set(5, 17, br[4]); c.set(9, 17, br[1])
    c.hline(6, 8, 17, br[5]); c.set(8, 17, br[3])
    for y, cols in (
        (18, (br[5], ak[6], br[4], br[2])),
        (19, (br[4], br[5], br[3], br[1])),
        (20, (br[3], br[4], br[2], br[1])),
    ):
        for i, col in enumerate(cols):
            c.set(6 + i - (1 if y in (18, 19) else 0), y, col)
    c.set(9, 18, br[1]); c.set(9, 19, br[1])
    c.hline(6, 8, 21, dw[1])  # contact shadow on table

    # 2) Glossy glazed COBALT VASE (x=11..14, y=16..21) with crisp white-blue glaze gleam
    c.hline(12, 13, 16, bl[4])
    c.set(12, 17, bl[3]); c.set(13, 17, bl[2])
    c.set(11, 18, bl[4]); c.set(12, 18, bl[5]); c.set(13, 18, bl[3]); c.set(14, 18, bl[1])
    c.set(11, 19, bl[3]); c.set(12, 19, bl[4]); c.set(13, 19, bl[2]); c.set(14, 19, bl[0])
    c.set(11, 20, bl[2]); c.set(12, 20, bl[3]); c.set(13, 20, bl[1]); c.set(14, 20, bl[0])
    c.hline(12, 13, 21, dw[1])

    # 3) Wide stacked painted desert BOWLS in center-right (x=16..21, y=18..22)
    # Upper wide bowl showing 3/4 interior ellipse!
    c.hline(17, 20, 18, cr[5])
    c.set(16, 19, cr[4]); c.set(17, 19, cr[6]); c.set(18, 19, bl[3]); c.set(19, 19, cr[4]); c.set(20, 19, cr[3]); c.set(21, 19, br[3])
    c.set(16, 20, br[5]); c.set(17, 20, br[4]); c.set(18, 20, rt[5]); c.set(19, 20, br[3]); c.set(20, 20, br[2]); c.set(21, 20, br[1])
    c.hline(17, 20, 21, br[2])
    c.hline(17, 20, 22, wd[2])

    # 4) Smaller cobalt & terracotta jugs on right (x=22..26, y=16..21)
    c.hline(23, 24, 16, rt[5])
    c.set(22, 17, rt[4]); c.set(23, 17, rt[6]); c.set(24, 17, rt[4]); c.set(25, 17, rt[2])
    c.set(22, 18, rt[4]); c.set(23, 18, rt[5]); c.set(24, 18, rt[3]); c.set(25, 18, rt[1])
    c.hline(23, 24, 19, dw[2])
    # Petite cobalt bowl in front-right (x=23..26, y=20..21)
    c.set(23, 20, bl[4]); c.set(24, 20, cr[5]); c.set(25, 20, bl[3]); c.set(26, 20, bl[1])
    c.hline(24, 25, 21, bl[2])

    # Lower shelf clay pots & cobalt jar (y=25..28)
    # Pot 1 (x=7..10)
    c.hline(8, 9, 25, br[4])
    c.set(7, 26, br[5]); c.set(8, 26, ak[5]); c.set(9, 26, br[3]); c.set(10, 26, br[1])
    c.set(7, 27, br[3]); c.set(8, 27, br[4]); c.set(9, 27, br[2]); c.set(10, 27, br[0])
    # Pot 2 cobalt jar (x=13..16)
    c.hline(14, 15, 25, bl[3])
    c.set(13, 26, bl[4]); c.set(14, 26, bl[5]); c.set(15, 26, bl[2]); c.set(16, 26, bl[0])
    c.set(13, 27, bl[2]); c.set(14, 27, bl[3]); c.set(15, 27, bl[1]); c.set(16, 27, bl[0])
    # Pot 3 wide terracotta bowl stack (x=19..24)
    c.hline(20, 23, 26, cr[4])
    c.hline(19, 24, 27, br[4]); c.set(23, 27, br[2]); c.set(24, 27, br[1])

    # Foreground large curved terracotta amphora beside left post (x=1..5, y=22..30)
    c.hline(2, 4, 22, br[5])
    c.set(1, 23, br[4]); c.set(3, 23, br[4]); c.set(5, 23, br[2])  # twin handles
    c.set(1, 24, br[3]); c.set(2, 24, ak[6]); c.set(3, 24, br[4]); c.set(4, 24, br[2]); c.set(5, 24, br[1])
    for y in (25, 26, 27):
        c.set(1, y, br[4] if y < 27 else br[3])
        c.set(2, y, ak[6] if y == 25 else br[5])
        c.set(3, y, br[4] if y < 27 else br[3])
        c.set(4, y, br[2])
        c.set(5, y, br[0])
    c.hline(2, 4, 28, br[2])
    c.hline(2, 4, 29, br[1])

    return c.save("de-ogv2-stall-pottery.png")


# ============================================================================
# 5. de-ogv2-stall-pottery-1.png (32x32)
# Burgundy & gold embroidered canopy, stepped shelves displaying
# turquoise-glazed urns, ewers, and hammered copper platters.
# ============================================================================
def gen_stall_pottery_1() -> Path:
    c = Canvas(32, 32)
    draw_ground_shadow_32(c)
    draw_ridge_beam(c, "darkwood", "yellow")
    # Rich burgundy cloth roof (alternating maple & aka deep crimson-burgundy folds) + gold embroidery
    draw_sloped_striped_canopy(
        c,
        R["maple"],
        R["aka"],
        num_stripes=5,
        valance_style="tassel",
        trim_ramp=R["yellow"],
    )
    # Extra gold diamond embroidery motif across sloped burgundy canopy (y=5..7)
    yl = R["yellow"]
    for cx in (7, 13, 19, 24):
        c.set(cx, 5, yl[4])
        c.set(cx - 1, 6, yl[3]); c.set(cx + 1, 6, yl[3])
        c.set(cx, 7, yl[2])

    draw_posts_and_recess(c, post_ramp="darkwood", recess_y1=18)

    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    tl = R["teal"]
    gl = R["glass"]
    og = R["orange"]
    rt = R["rooftile"]
    mp = R["maple"]

    # 3-stepped draped/timber bazaar shelves:
    # Step 1 (rear high shelf y=16..18), Step 2 (mid counter y=19..23), Step 3 (front base plinth y=24..29)
    c.rect(5, 16, 26, 18, dw[3])
    c.hline(5, 26, 16, cd[4])
    c.rect(4, 19, 27, 22, mp[1])  # burgundy velvet runner over counter!
    c.hline(4, 27, 19, cd[4])
    c.hline(3, 28, 23, yl[3])     # gold-trimmed counter edge
    c.set(3, 23, og[2]); c.set(28, 23, og[1])
    c.rect(4, 24, 27, 29, dw[2])
    c.hline(4, 27, 24, dw[0])
    # Carved wooden lower shelf recess (x=6..23, y=25..28)
    c.rect(6, 25, 23, 28, dw[0])
    c.hline(6, 23, 28, wd[3])

    # Hammered COPPER PLATTERS propped upright along rear shelf (y=13..17)!
    def copper_platter(px: int, py: int) -> None:
        """5x5 round hammered copper tray catching diagonal specular gleam."""
        c.hline(px + 1, px + 3, py, og[4])
        c.set(px, py + 1, og[4]); c.set(px + 1, py + 1, og[5]); c.set(px + 2, py + 1, yl[5]); c.set(px + 3, py + 1, og[3]); c.set(px + 4, py + 1, og[2])
        c.set(px, py + 2, og[3]); c.set(px + 1, py + 2, og[4]); c.set(px + 2, py + 2, og[3]); c.set(px + 3, py + 2, og[2]); c.set(px + 4, py + 2, og[1])
        c.set(px, py + 3, og[2]); c.set(px + 1, py + 3, og[3]); c.set(px + 2, py + 3, og[2]); c.set(px + 3, py + 3, og[1]); c.set(px + 4, py + 3, og[0])
        c.hline(px + 1, px + 3, py + 4, og[1])

    copper_platter(6, 13)
    copper_platter(19, 13)

    # Tall slender brass/turquoise EWER at rear center (x=13..16, y=13..18)
    c.set(14, 13, yl[5])  # finial spire
    c.hline(14, 15, 14, yl[3])
    c.set(12, 15, yl[4])  # curved spout left!
    c.set(13, 15, tl[4]); c.set(14, 15, tl[5]); c.set(15, 15, tl[2]); c.set(16, 15, yl[3])  # handle right
    c.set(13, 16, tl[3]); c.set(14, 16, gl[6]); c.set(15, 16, tl[2]); c.set(16, 16, yl[2])
    c.set(13, 17, tl[2]); c.set(14, 17, tl[3]); c.set(15, 17, tl[1])
    c.hline(14, 15, 18, yl[2])

    # Mid counter (y=18..22):
    # 1) Plump TURQUOISE-GLAZED URN on left (x=6..9, y=18..22)
    c.hline(7, 8, 18, tl[4])
    c.set(6, 19, tl[4]); c.set(7, 19, tl[5]); c.set(8, 19, tl[3]); c.set(9, 19, tl[1])
    c.set(6, 20, tl[3]); c.set(7, 20, gl[5]); c.set(8, 20, tl[2]); c.set(9, 20, tl[0])
    c.set(6, 21, tl[2]); c.set(7, 21, tl[3]); c.set(8, 21, tl[1]); c.set(9, 21, tl[0])
    c.hline(7, 8, 22, dw[1])

    # 2) Spouted copper & gold EWER in center (x=11..14, y=18..22)
    c.set(12, 18, yl[5])
    c.set(11, 19, og[4]); c.set(12, 19, yl[4]); c.set(13, 19, og[3]); c.set(14, 19, og[2])
    c.set(11, 20, og[3]); c.set(12, 20, og[5]); c.set(13, 20, og[3]); c.set(14, 20, og[1])
    c.hline(12, 13, 21, og[2])
    c.hline(12, 13, 22, dw[1])

    # 3) Horizontal hammered copper tray + petite turquoise goblets (x=16..21, y=20..22)
    c.hline(16, 21, 21, og[4]); c.set(20, 21, og[3]); c.set(21, 21, og[2])
    c.hline(17, 20, 22, og[2])
    c.set(17, 19, tl[5]); c.set(17, 20, tl[3])
    c.set(19, 19, tl[4]); c.set(19, 20, tl[2])

    # 4) Twin-handled turquoise amphora on right (x=22..26, y=18..22)
    c.hline(23, 25, 18, yl[4])
    c.set(22, 19, yl[3]); c.set(23, 19, tl[5]); c.set(24, 19, tl[3]); c.set(25, 19, tl[2]); c.set(26, 19, yl[2])
    c.set(23, 20, tl[4]); c.set(24, 20, tl[3]); c.set(25, 20, tl[1])
    c.hline(23, 25, 21, tl[2])

    # Lower recessed shelf (y=25..28): hammered copper bowls & glazed jars
    c.hline(8, 11, 26, og[4]); c.hline(7, 12, 27, og[2])
    c.rect(15, 25, 17, 27, tl[3]); c.set(15, 25, tl[5]); c.set(17, 26, tl[1]); c.set(17, 27, tl[0])
    c.hline(19, 22, 26, yl[4]); c.hline(19, 22, 27, og[2])

    # Foreground large turquoise-glazed floor urn + copper basin at front-right (x=24..30, y=23..30)
    c.hline(26, 28, 23, yl[4])
    c.set(25, 24, tl[4]); c.set(26, 24, tl[5]); c.set(27, 24, tl[3]); c.set(28, 24, tl[2]); c.set(29, 24, tl[1])
    for y in (25, 26, 27):
        c.set(25, y, tl[3] if y < 27 else tl[2])
        c.set(26, y, gl[6] if y == 25 else tl[4])
        c.set(27, y, tl[3] if y < 27 else tl[2])
        c.set(28, y, tl[2] if y == 25 else tl[1])
        c.set(29, y, tl[0])
    c.hline(26, 28, 28, tl[1])
    c.hline(26, 28, 29, yl[2])

    return c.save("de-ogv2-stall-pottery-1.png")


# ============================================================================
# 6. de-ogv2-stall-spice.png (32x32)
# Rich teal & ochre striped canopy, 3/4 open burlap sacks & wooden bowls mounded
# with vivid conical piles of saffron gold, paprika crimson, turmeric, and green
# cardamom + tiny brass scoop.
# ============================================================================
def gen_stall_spice() -> Path:
    c = Canvas(32, 32)
    draw_ground_shadow_32(c)
    draw_ridge_beam(c, "wood", "yellow")
    draw_sloped_striped_canopy(
        c,
        R["teal"],
        R["rooftile"],
        num_stripes=7,
        valance_style="scallop",
        trim_ramp=R["yellow"],
    )
    draw_posts_and_recess(c, post_ramp="wood", recess_y1=18)

    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["straw"]
    cr = R["cream"]
    ea = R["earth"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    fl = R["foliage"]
    ms = R["moss"]

    # Hanging red chili strings & dried herb bundles under eave (y=12..16)
    for y, col in ((13, rd[4]), (14, rd[3]), (15, rd[2]), (16, rd[1])):
        c.set(6, y, col)
    c.set(6, 12, fl[3])
    for y, col in ((13, ms[4]), (14, ms[3]), (15, ms[2])):
        c.set(24, y, col); c.set(25, y, ms[1])

    # 3/4 Wooden counter table (y=18..23) + low front timber pallet for burlap sacks (y=24..29)
    for y in range(18, 23):
        for x in range(4, 28):
            c.set(x, y, cd[3] if y < 20 else cd[4])
    c.hline(3, 28, 23, cd[5])
    c.set(3, 23, wd[2]); c.set(28, 23, wd[1])
    c.rect(4, 24, 27, 29, dw[1])
    c.hline(3, 28, 29, wd[3])  # low timber pallet base under front sacks!

    def draw_spice_bowl(cx: int, by: int, cone_ramp: list[tuple[int, int, int, int]]) -> None:
        """Turned wooden bowl on 3/4 counter holding a vivid conical spice mound."""
        # Conical pile (lit left slope, shaded right slope)
        c.set(cx, by - 3, cone_ramp[min(len(cone_ramp) - 1, 5)])
        c.set(cx - 1, by - 2, cone_ramp[min(len(cone_ramp) - 1, 5)])
        c.set(cx, by - 2, cone_ramp[4])
        c.set(cx + 1, by - 2, cone_ramp[3])
        c.set(cx - 2, by - 1, cone_ramp[4])
        c.set(cx - 1, by - 1, cone_ramp[min(len(cone_ramp) - 1, 5)])
        c.set(cx, by - 1, cone_ramp[3])
        c.set(cx + 1, by - 1, cone_ramp[2])
        c.set(cx + 2, by - 1, cone_ramp[1])
        # Wooden bowl rim & curved base
        c.set(cx - 2, by, wd[5]); c.set(cx - 1, by, wd[4]); c.set(cx, by, wd[3]); c.set(cx + 1, by, wd[2]); c.set(cx + 2, by, wd[1])
        c.hline(cx - 1, cx + 1, by + 1, dw[1])

    # 4 Vivid spice bowls along the counter (y=19..21):
    # 1) Saffron gold (cx=7, by=20)
    draw_spice_bowl(7, 20, yl)
    c.set(7, 18, og[4])  # rich saffron threads accent
    # Tiny gleaming BRASS SCOOP resting diagonally in saffron bowl!
    c.set(9, 17, yl[5])   # brass handle tip
    c.set(8, 18, yl[4])   # scoop shaft
    c.set(8, 19, og[3])   # scoop bowl

    # 2) Paprika crimson (cx=13, by=20)
    draw_spice_bowl(13, 20, rd)

    # 3) Warm turmeric orange-ochre (cx=19, by=20)
    draw_spice_bowl(19, 20, og)

    # 4) Green cardamom pods (cx=24, by=20)
    draw_spice_bowl(24, 20, fl)
    c.set(24, 18, ms[4])

    # 3 Plump 3/4 Open Rolled-Cuff BURLAP SACKS across foreground (y=22..29)!
    def draw_burlap_sack(sx0: int, sx1: int, spice_rmp: list[tuple[int, int, int, int]], has_scoop: bool = False) -> None:
        cx = (sx0 + sx1) // 2
        # Conical spice mound rising out of open sack mouth (y=22..24)
        c.hline(cx - 1, cx + 1, 22, spice_rmp[min(len(spice_rmp) - 1, 5)])
        c.set(cx + 1, 22, spice_rmp[3])
        for x in range(sx0 + 1, sx1):
            c.set(x, 23, spice_rmp[4] if x <= cx else spice_rmp[2])
        if has_scoop:
            # Tiny brass scoop handle poking out!
            c.set(sx1, 21, yl[5])
            c.set(sx1 - 1, 22, yl[4])
        # Rolled 3/4 burlap cuff at y=24..25
        for x in range(sx0, sx1 + 1):
            if x == sx0:
                c.set(x, 24, st[3]); c.set(x, 25, st[2])
            elif x == sx1:
                c.set(x, 24, st[1]); c.set(x, 25, st[0])
            else:
                c.set(x, 24, cr[4] if x <= cx else st[3])
                c.set(x, 25, st[1] if x > cx else st[2])  # crease under rolled cuff
        # Plump woven sack belly y=26..28
        for y in range(26, 29):
            for x in range(sx0, sx1 + 1):
                if x == sx0:
                    c.set(x, y, st[3] if y < 28 else st[2])
                elif x == sx1:
                    c.set(x, y, st[0])
                else:
                    weave = st[4] if ((x + y) % 2 == 0 and x <= cx) else (st[3] if x <= cx + 1 else ea[1])
                    if y == 28:
                        weave = ea[0] if x > cx else st[1]
                    c.set(x, y, weave)

    # Left sack (x=4..10): Crimson paprika/sumac
    draw_burlap_sack(4, 10, rd, has_scoop=False)
    # Center sack (x=12..19): Golden saffron/turmeric + brass scoop!
    draw_burlap_sack(12, 19, yl, has_scoop=True)
    # Right sack (x=21..27): Aromatic green cardamom/mint
    draw_burlap_sack(21, 27, ms, has_scoop=False)

    return c.save("de-ogv2-stall-spice.png")


# ============================================================================
# 7. de-ogv2-aloe.png (16x16, 1x1)
# Crisp 3/4 desert aloe vera rosette plant — 7-9 fleshy serrated blue-green
# succulent leaves radiating from a sunlit center with pale edge teeth and
# compact desert pebble/shadow base.
# ============================================================================
def gen_aloe() -> Path:
    c = Canvas(16, 16)
    ink = R["ink"]
    pv = R["pavement"]
    ea = R["earth"]
    st = R["stone"]
    sw = R["straw"]
    tl = R["teal"]
    md = R["midori"]
    cr = R["cream"]

    # 1) Compact desert pebble & sandy earth base + 2-step opaque ground shadow (y=11..15)
    for x in range(4, 14):
        c.set(x, 15, pv[0] if x >= 11 else ink[0])
    for x in range(2, 15):
        c.set(x, 14, pv[0] if x in (2, 14) else ink[0])
    for x in range(2, 14):
        c.set(x, 13, ink[0] if x >= 9 else ea[0])

    # Desert pebbles nestled at base (left & front-right)
    c.set(3, 12, st[4]); c.set(4, 12, st[3]); c.set(3, 13, st[2])
    c.set(11, 13, st[3]); c.set(12, 13, st[2]); c.set(13, 13, st[1])
    c.set(6, 13, ea[3]); c.set(7, 13, sw[2]); c.set(8, 13, ea[1])

    # 2) 8 Fleshy serrated blue-green aloe blades radiating in 3/4 perspective:
    # Blade 1: Back-left upright blade (reaching (4, 1))
    for x, y, col in [
        (4, 1, md[6]),
        (4, 2, tl[4]), (5, 2, tl[2]),
        (5, 3, md[6]), (6, 3, tl[3]),  # pale tooth at (5,3)
        (5, 4, tl[3]), (6, 4, tl[2]), (7, 4, md[1]),
        (6, 5, tl[3]), (7, 5, tl[2]),
    ]:
        c.set(x, y, col)

    # Blade 2: Back-center-right upright blade (reaching (10, 1))
    for x, y, col in [
        (10, 1, md[6]),
        (9, 2, tl[4]), (10, 2, tl[2]),
        (8, 3, tl[3]), (9, 3, tl[2]), (10, 3, md[6]),  # pale tooth at (10,3)
        (8, 4, tl[3]), (9, 4, tl[1]),
        (8, 5, tl[2]), (9, 5, md[1]),
    ]:
        c.set(x, y, col)

    # Blade 3: Upper-left diagonal fleshy blade (reaching (1, 4))
    for x, y, col in [
        (1, 4, cr[5]),  # sharp pale tip
        (2, 4, tl[4]), (2, 5, tl[2]),
        (3, 5, md[6]), (4, 5, tl[4]), (3, 6, tl[1]),  # serrated upper edge
        (4, 6, tl[3]), (5, 6, tl[4]), (5, 7, md[1]),
    ]:
        c.set(x, y, col)

    # Blade 4: Upper-right diagonal fleshy blade (reaching (14, 4))
    for x, y, col in [
        (14, 4, md[6]),
        (12, 4, md[6]), (13, 4, tl[3]),
        (11, 5, tl[4]), (12, 5, tl[2]), (13, 5, tl[1]),
        (10, 6, tl[3]), (11, 6, tl[2]), (12, 6, md[0]),
    ]:
        c.set(x, y, col)

    # Blade 5: Wide horizontal-left arching blade (reaching (1, 8))
    for x, y, col in [
        (1, 8, md[6]),
        (2, 7, cr[5]), (2, 8, tl[4]), (2, 9, tl[1]),
        (3, 7, tl[4]), (3, 8, tl[3]), (3, 9, md[0]),
        (4, 7, md[6]), (4, 8, tl[3]), (4, 9, tl[1]),
        (5, 8, tl[4]), (6, 8, tl[3]),
    ]:
        c.set(x, y, col)

    # Blade 6: Wide horizontal-right arching blade (reaching (14, 8))
    for x, y, col in [
        (14, 8, md[6]),
        (13, 7, md[6]), (13, 8, tl[3]), (13, 9, tl[0]),
        (11, 7, tl[4]), (12, 7, tl[3]), (12, 8, tl[2]), (12, 9, md[0]),
        (9, 7, tl[3]), (10, 7, tl[3]), (10, 8, tl[2]), (11, 8, tl[1]), (11, 9, tl[0]),
    ]:
        c.set(x, y, col)

    # Sunlit central rosette heart + emerging inner upright bud (7..8, 5..8)
    c.set(7, 3, md[7])
    c.set(7, 4, tl[5]); c.set(8, 4, tl[3])
    c.set(7, 6, md[7]); c.set(8, 6, tl[5])
    c.set(6, 7, tl[5]); c.set(7, 7, tl[4]); c.set(8, 7, tl[3])
    c.set(7, 8, tl[3]); c.set(8, 8, tl[2])

    # Blade 7: Foreshortened front-left succulent blade (reaching (3, 11))
    for x, y, col in [
        (6, 9, tl[4]), (7, 9, tl[2]),
        (5, 9, md[6]), (5, 10, tl[4]), (6, 10, tl[2]), (6, 11, tl[0]),
        (4, 10, tl[4]), (4, 11, tl[3]), (5, 11, tl[1]),
        (3, 11, cr[5]), (4, 12, md[0]),
    ]:
        c.set(x, y, col)

    # Blade 8: Foreshortened front-right succulent blade (reaching (11, 12))
    for x, y, col in [
        (8, 9, tl[3]), (9, 9, tl[2]),
        (8, 10, tl[2]), (9, 10, tl[4]), (10, 10, md[6]),  # pale edge tooth
        (8, 11, md[0]), (9, 11, tl[3]), (10, 11, tl[2]), (11, 11, tl[1]),
        (10, 12, tl[0]), (11, 12, md[6]),
    ]:
        c.set(x, y, col)

    # Blade 9: Short central front tongue blade (reaching (7, 12))
    c.set(7, 10, tl[4])
    c.set(7, 11, tl[5]); c.set(8, 11, tl[2])
    c.set(7, 12, md[6]); c.set(8, 12, tl[0])

    return c.save("de-ogv2-aloe.png")


def main() -> None:
    outputs = [
        gen_stall_lantern(),
        gen_stall_fruit(),
        gen_stall_fruit_1(),
        gen_stall_pottery(),
        gen_stall_pottery_1(),
        gen_stall_spice(),
        gen_aloe(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
