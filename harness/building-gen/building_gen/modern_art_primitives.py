"""High-Craft 3/4 Top-Down Architectural Pixel Primitives for Global Modern 2,000 Catalog.

All primitives strictly draw in the locked `fable-city.json` palette (42 ramps, 260 colors),
using top-left directional sunlight, material-colored contours (never pure #000000),
tactile pixel textures (brick, stucco, concrete seam, glass curtain, kawara/terracotta/corrugated/slate roof),
and genuine 3/4 top-down depth.
"""
from __future__ import annotations

from PIL import Image

from .modern2000_lib import TRANSPARENT, ramp, rc


def _fill(im: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    px = im.load()
    w, h = im.size
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            px[x, y] = col


def _set(im: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = im.size
    if 0 <= x < w and 0 <= y < h:
        im.putpixel((x, y), col)


def make_parapet_deck_9slice(
    deck_ramp: str,
    parapet_ramp: str,
    *,
    deck_style: str = "concrete",  # "concrete" | "gravel" | "tile" | "terracotta" | "metal" | "garden"
    parapet_thick: int = 3,
    trim_ramp: str | None = None,
) -> dict[str, Image.Image]:
    """Generate a complete 9-slice 3/4 flat roof deck (nw, n, ne, w, cA, cB, e, sw, s, se) of 16x16 tiles.

    Top-left light: north/west outer coping catches bright highlight; inner north/west parapet casts
    a crisp 2px shadow onto the recessed roof deck; south parapet shows its coping + front bevel lip.
    """
    dr = ramp(deck_ramp)
    pr = ramp(parapet_ramp)
    tr = ramp(trim_ramp) if trim_ramp else pr
    n_d, n_p = len(dr), len(pr)
    d_sh = dr[max(0, n_d // 2 - 2)]
    d_lo = dr[max(0, n_d // 2 - 1)]
    d_mid = dr[n_d // 2]
    d_hi = dr[min(n_d - 1, n_d // 2 + 1)]
    d_spec = dr[min(n_d - 1, n_d - 1)]

    p_out = pr[0]
    p_sh = pr[min(n_p - 1, 1)]
    p_mid = pr[min(n_p - 1, max(2, n_p // 2))]
    p_hi = pr[min(n_p - 1, max(3, n_p - 2))]
    p_top = tr[-1]

    def paint_deck(im: Image.Image, variant: int = 0) -> None:
        px = im.load()
        for y in range(16):
            for x in range(16):
                if deck_style == "concrete":
                    if (y == 7 or x == 7) and (x + y) % 2 == 0:
                        px[x, y] = d_lo
                    elif (x * 5 + y * 11 + variant * 3) % 19 == 0:
                        px[x, y] = d_hi
                    elif (x * 7 + y * 3 + variant * 5) % 23 == 0:
                        px[x, y] = d_lo
                    else:
                        px[x, y] = d_mid
                elif deck_style == "gravel":
                    h = (x * 17 + y * 31 + variant * 13) % 11
                    px[x, y] = d_lo if h < 3 else (d_hi if h == 9 else d_mid)
                elif deck_style == "tile":
                    if y % 8 == 0 or x % 8 == 0:
                        px[x, y] = d_lo
                    elif y % 8 == 1 or x % 8 == 1:
                        px[x, y] = d_hi
                    else:
                        px[x, y] = d_mid
                elif deck_style == "terracotta":
                    if y % 4 == 0:
                        px[x, y] = d_lo
                    elif (x + (y // 4) * 4) % 8 == 0:
                        px[x, y] = d_sh
                    elif y % 4 == 1:
                        px[x, y] = d_hi
                    else:
                        px[x, y] = d_mid
                elif deck_style == "metal":
                    # Standing-seam sheet metal deck
                    if x % 4 == 0:
                        px[x, y] = d_lo
                    elif x % 4 == 1:
                        px[x, y] = d_hi
                    elif y == 8 and variant == 1:
                        px[x, y] = d_lo
                    else:
                        px[x, y] = d_mid
                elif deck_style == "garden":
                    g = ramp("foliage")
                    if x in (0, 15) or y in (0, 15):
                        px[x, y] = d_mid
                    elif x in (1, 14) or y in (1, 14):
                        px[x, y] = d_lo
                    else:
                        h = (x * 13 + y * 7 + variant * 5) % 9
                        px[x, y] = g[3] if h < 2 else (g[5] if h > 6 else g[4])
        if variant == 1 and deck_style in ("concrete", "gravel"):
            # Subtle roof drain / expansion square
            _fill(im, 5, 5, 11, 11, d_lo)
            _fill(im, 6, 6, 10, 10, d_mid)
            _fill(im, 7, 7, 9, 9, d_sh)

    out: dict[str, Image.Image] = {}
    t = parapet_thick

    # Center A & B
    for k, var in (("cA", 0), ("cB", 1)):
        im = Image.new("RGBA", (16, 16), d_mid)
        paint_deck(im, var)
        out[k] = im

    # Helper to draw parapet edges onto a copy of deck
    for key in ("nw", "n", "ne", "w", "e", "sw", "s", "se"):
        im = Image.new("RGBA", (16, 16), d_mid)
        paint_deck(im, 0)
        has_n = "n" in key
        has_s = "s" in key
        has_w = "w" in key
        has_e = "e" in key

        # Inner drop shadow from N and W parapets onto deck
        if has_n:
            _fill(im, 0, t, 16, t + 2, d_sh)
            _fill(im, 0, t + 2, 16, t + 3, d_lo)
        if has_w:
            _fill(im, t, 0, t + 2, 16, d_sh)

        # Parapet walls
        if has_n:
            _fill(im, 0, 0, 16, 1, p_out)
            _fill(im, 0, 1, 16, t, p_top)
            _fill(im, 0, t - 1, 16, t, p_sh)
        if has_w:
            _fill(im, 0, 0, 1, 16, p_out)
            _fill(im, 1, 0, t, 16, p_hi)
            _fill(im, t - 1, 0, t, 16, p_sh)
        if has_e:
            _fill(im, 16 - t, 0, 15, 16, p_mid)
            _fill(im, 16 - t, 0, 16 - t + 1, 16, p_hi)
            _fill(im, 15, 0, 16, 16, p_out)
        if has_s:
            # Front coping + outer cornice bevel facing camera
            _fill(im, 0, 16 - t - 2, 16, 16 - t - 1, d_lo)
            _fill(im, 0, 16 - t - 1, 16, 16 - t + 1, p_top)
            _fill(im, 0, 16 - t + 1, 16, 15, p_mid)
            _fill(im, 0, 15, 16, 16, p_out)

        # Clean outer corners
        if has_n and has_w:
            _fill(im, 0, 0, 1, 1, TRANSPARENT)
            _set(im, 1, 1, p_out)
            _fill(im, 1, 1, t, t, p_top)
            _set(im, 0, 1, p_out)
            _set(im, 1, 0, p_out)
        if has_n and has_e:
            _fill(im, 15, 0, 16, 1, TRANSPARENT)
            _set(im, 14, 0, p_out)
            _set(im, 15, 1, p_out)
            _fill(im, 16 - t, 1, 15, t, p_hi)
        if has_s and has_w:
            _fill(im, 0, 16 - t - 1, 1, 16, p_out)
            _fill(im, 1, 16 - t - 1, t, 15, p_hi)
        if has_s and has_e:
            _fill(im, 15, 16 - t - 1, 16, 16, p_out)
            _fill(im, 16 - t, 16 - t - 1, 15, 15, p_mid)
        out[key] = im

    return out


def make_sloped_roof_set(
    roof_ramp: str,
    ridge_ramp: str | None = None,
    *,
    pattern: str = "kawara",  # "kawara" | "terracotta" | "slate" | "corrugated" | "shingle" | "mansard" | "thatch"
) -> dict[str, Image.Image]:
    """Generate a 3/4 sloped roof set (ridge_l, ridge_m, ridge_r, slope_l, slope_mA, slope_mB, slope_r, eave_l, eave_m, eave_r) of 16x16 tiles.

    Ensures rich 3/4 top-down pitch depth when stacked >= 2 rows (ridge + slope + eave).
    """
    rr = ramp(roof_ramp)
    gr = ramp(ridge_ramp) if ridge_ramp else rr
    n = len(rr)
    c_out = rr[0]
    c_dk = rr[min(n - 1, 1)]
    c_lo = rr[min(n - 1, max(1, n // 2 - 1))]
    c_mid = rr[n // 2]
    c_hi = rr[min(n - 1, n // 2 + 1)]
    c_top = rr[-1]

    r_out = gr[0]
    r_mid = gr[len(gr) // 2]
    r_hi = gr[-1]

    def paint_slope(im: Image.Image, row_kind: str, side: str, var: int = 0) -> None:
        px = im.load()
        for y in range(16):
            for x in range(16):
                if pattern == "kawara":
                    # Japanese / East Asian ribbed clay roof tiles
                    rib = x % 4
                    course = y % 6
                    if course == 5:
                        col = c_dk
                    elif rib == 0:
                        col = c_lo
                    elif rib == 1:
                        col = c_hi if course < 3 else c_mid
                    elif rib == 2:
                        col = c_mid
                    else:
                        col = c_lo if course >= 3 else c_mid
                elif pattern == "terracotta":
                    # Mediterranean / Latin / Chinese curved barrel tiles
                    rib = x % 4
                    course = y % 5
                    if course == 4:
                        col = c_dk
                    elif rib == 1:
                        col = c_top if course == 0 else c_hi
                    elif rib == 2:
                        col = c_mid
                    else:
                        col = c_lo
                elif pattern == "slate":
                    # European overlapping diamond/rect slate shingles
                    off = (y // 4) * 2
                    sx = (x + off) % 4
                    sy = y % 4
                    if sy == 3:
                        col = c_dk
                    elif sx == 0:
                        col = c_lo
                    elif sy == 0 and (x + y + var) % 5 == 0:
                        col = c_hi
                    else:
                        col = c_mid
                elif pattern == "corrugated":
                    # Corrugated tin/steel sheet roof
                    if x % 3 == 0:
                        col = c_lo
                    elif x % 3 == 1:
                        col = c_hi if (y + var * 3) % 8 != 0 else c_top
                    else:
                        col = c_mid
                    if y == 8:
                        col = c_dk if x % 2 == 0 else c_lo
                elif pattern == "shingle":
                    # American asphalt/wood shingles
                    off = (y // 4) * 3
                    sy = y % 4
                    if sy == 3:
                        col = c_dk
                    elif (x + off) % 5 == 0:
                        col = c_lo
                    elif sy == 0:
                        col = c_hi if (x + var) % 3 == 0 else c_mid
                    else:
                        col = c_mid
                elif pattern == "mansard":
                    # Steep Parisian zinc/slate mansard with standing seams
                    if x % 6 == 0:
                        col = c_dk
                    elif x % 6 == 1:
                        col = c_hi
                    elif y % 5 == 4:
                        col = c_lo
                    else:
                        col = c_mid
                else:  # thatch
                    h = (x * 7 + y * 5 + var * 3) % 7
                    col = c_dk if y % 4 == 3 and h < 3 else (c_hi if h == 0 else (c_lo if h == 5 else c_mid))
                px[x, y] = col

        # Ridge cap along top of ridge row
        if row_kind == "ridge":
            _fill(im, 0, 0, 16, 2, TRANSPARENT)
            _fill(im, 0, 2, 16, 3, r_out)
            _fill(im, 0, 3, 16, 5, r_hi)
            _fill(im, 0, 5, 16, 7, r_mid)
            _fill(im, 0, 7, 16, 8, c_out)

        # Eave fascia + underside overhang shadow along bottom of eave row
        if row_kind == "eave":
            _fill(im, 0, 12, 16, 13, c_hi)
            _fill(im, 0, 13, 16, 15, c_dk)
            _fill(im, 0, 15, 16, 16, c_out)
            if pattern in ("kawara", "terracotta"):
                for rx in range(1, 16, 4):
                    _set(im, rx, 13, r_hi)
                    _set(im, rx + 1, 13, r_mid)

        # Left / right roof gable edge bevels
        if side == "l":
            y_start = 2 if row_kind == "ridge" else 0
            _fill(im, 0, 0, 1, 16, TRANSPARENT)
            _fill(im, 1, y_start, 2, 16, c_out)
            _fill(im, 2, y_start + (1 if row_kind == "ridge" else 0), 3, 15, r_hi)
        elif side == "r":
            y_start = 2 if row_kind == "ridge" else 0
            _fill(im, 15, 0, 16, 16, TRANSPARENT)
            _fill(im, 14, y_start, 15, 16, c_out)
            _fill(im, 13, y_start + (1 if row_kind == "ridge" else 0), 14, 15, c_dk)

    out: dict[str, Image.Image] = {}
    for rk in ("ridge", "slope", "eave"):
        for side in ("l", "m", "r"):
            if rk == "slope" and side == "m":
                for var, suf in ((0, "mA"), (1, "mB")):
                    im = Image.new("RGBA", (16, 16), TRANSPARENT)
                    paint_slope(im, rk, side, var)
                    out[f"{rk}_{suf}"] = im
            else:
                im = Image.new("RGBA", (16, 16), TRANSPARENT)
                paint_slope(im, rk, side, 0)
                out[f"{rk}_{side}"] = im
    return out


def make_wall_set(
    wall_ramp: str,
    trim_ramp: str,
    *,
    texture: str = "stucco",  # "stucco" | "brick" | "concrete_panel" | "curtain_glass" | "wood_siding" | "stone_ashlar" | "tile_grid" | "corrugated" | "adobe"
    plinth_ramp: str | None = None,
) -> dict[str, Image.Image]:
    """Generate 16x16 wall tiles: upper (l, mA, mB, r) + ground-floor plinth (gf_l, gf_m, gf_r)."""
    wr = ramp(wall_ramp)
    tr = ramp(trim_ramp)
    pr = ramp(plinth_ramp) if plinth_ramp else tr
    n = len(wr)
    w_out = wr[0]
    w_dk = wr[min(n - 1, 1)]
    w_lo = wr[min(n - 1, max(1, n // 2 - 1))]
    w_mid = wr[n // 2]
    w_hi = wr[min(n - 1, n // 2 + 1)]
    w_top = wr[-1]

    t_out = tr[0]
    t_lo = tr[min(len(tr) - 1, 1)]
    t_mid = tr[len(tr) // 2]
    t_hi = tr[-1]

    p_out = pr[0]
    p_lo = pr[min(len(pr) - 1, 1)]
    p_mid = pr[len(pr) // 2]
    p_hi = pr[min(len(pr) - 1, max(2, len(pr) - 2))]

    def paint_tex(im: Image.Image, var: int = 0) -> None:
        px = im.load()
        for y in range(16):
            for x in range(16):
                if texture == "stucco":
                    h = (x * 13 + y * 29 + var * 7) % 19
                    px[x, y] = w_lo if h == 0 else (w_hi if h == 11 else w_mid)
                elif texture == "brick":
                    row = y // 4
                    off = (row % 2) * 4
                    if y % 4 == 3 or (x + off) % 8 == 7:
                        px[x, y] = w_lo
                    elif y % 4 == 0:
                        px[x, y] = w_hi if (x + row + var) % 5 != 0 else w_mid
                    else:
                        px[x, y] = w_dk if (x + row * 3 + var) % 11 == 0 else w_mid
                elif texture == "concrete_panel":
                    if y in (0, 15) or x in (0, 8):
                        px[x, y] = w_lo
                    elif y == 1 or x in (1, 9):
                        px[x, y] = w_hi
                    elif (x * 7 + y * 11 + var * 5) % 23 == 0:
                        px[x, y] = w_lo
                    else:
                        px[x, y] = w_mid
                elif texture == "curtain_glass":
                    gl = ramp("glass")
                    if x in (0, 8) or y in (0, 14, 15):
                        px[x, y] = t_lo if y == 15 else t_mid
                    elif y == 1:
                        px[x, y] = gl[1]
                    elif (x + y + var * 2) % 7 in (0, 1) and y < 12:
                        px[x, y] = gl[5]
                    elif y > 10:
                        px[x, y] = gl[2]
                    else:
                        px[x, y] = gl[3] if x % 8 < 4 else gl[4]
                elif texture == "wood_siding":
                    if y % 4 == 3:
                        px[x, y] = w_dk
                    elif y % 4 == 0:
                        px[x, y] = w_hi
                    elif (x + y * 2 + var) % 13 == 0:
                        px[x, y] = w_lo
                    else:
                        px[x, y] = w_mid
                elif texture == "stone_ashlar":
                    row = y // 5
                    off = (row % 2) * 5
                    if y % 5 == 4 or (x + off) % 10 == 9:
                        px[x, y] = w_dk
                    elif y % 5 == 0 or (x + off) % 10 == 0:
                        px[x, y] = w_hi
                    else:
                        px[x, y] = w_mid if (x + y + var) % 7 != 0 else w_lo
                elif texture == "tile_grid":
                    if y % 4 == 3 or x % 4 == 3:
                        px[x, y] = w_lo
                    elif y % 4 == 0 and x % 4 == 0:
                        px[x, y] = w_top
                    else:
                        px[x, y] = w_mid
                elif texture == "corrugated":
                    if x % 3 == 0:
                        px[x, y] = w_lo
                    elif x % 3 == 1:
                        px[x, y] = w_hi
                    else:
                        px[x, y] = w_mid
                else:  # adobe
                    h = (x * 11 + y * 17 + var * 9) % 13
                    px[x, y] = w_hi if h in (0, 1) else (w_lo if h == 7 else w_mid)

        # Floor belt cornice at top & subtle underside band at bottom
        if texture != "curtain_glass":
            _fill(im, 0, 0, 16, 1, t_hi)
            _fill(im, 0, 1, 16, 2, w_lo)
            _fill(im, 0, 15, 16, 16, t_lo)

    out: dict[str, Image.Image] = {}
    for key, side, var, is_gf in (
        ("l", "l", 0, False), ("mA", "m", 0, False), ("mB", "m", 1, False), ("r", "r", 0, False),
        ("gf_l", "l", 0, True), ("gf_m", "m", 0, True), ("gf_r", "r", 0, True),
    ):
        im = Image.new("RGBA", (16, 16), w_mid)
        paint_tex(im, var)
        if is_gf:
            # Ground foundation plinth + contact shadow at bottom 4px
            _fill(im, 0, 11, 16, 12, p_hi)
            _fill(im, 0, 12, 16, 15, p_mid)
            _fill(im, 0, 14, 16, 15, p_lo)
            _fill(im, 0, 15, 16, 16, p_out)
        if side == "l":
            _fill(im, 0, 0, 1, 16, w_out)
            _fill(im, 1, 0, 2, 16, w_hi if not is_gf else t_hi)
        elif side == "r":
            _fill(im, 14, 0, 15, 16, w_dk)
            _fill(im, 15, 0, 16, 16, w_out)
        out[key] = im
    return out


def make_window_overlay(
    frame_ramp: str,
    glass_ramp: str = "glass",
    *,
    style: str = "casement",  # "casement" | "ribbon" | "arched" | "shoji" | "balcony_french" | "louver" | "shopfront_2x1"
    sill_ramp: str | None = None,
    lit: bool = False,
) -> Image.Image:
    """Create a transparent-background 16x16 (or 32x16 for shopfront_2x1) window overlay."""
    fr = ramp(frame_ramp)
    gl = ramp(glass_ramp)
    sr = ramp(sill_ramp) if sill_ramp else fr
    f_out, f_lo, f_mid, f_hi = fr[0], fr[min(len(fr) - 1, 1)], fr[len(fr) // 2], fr[-1]
    s_lo, s_hi = sr[min(len(sr) - 1, 1)], sr[-1]
    g_dk, g_mid, g_hi = (rc("amber", 2), rc("amber", 3), rc("amber", 4)) if (lit and "amber" in RAMPS_HEX) else (
        (rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)) if lit else (gl[1], gl[3], gl[5])
    )

    if style == "shopfront_2x1":
        im = Image.new("RGBA", (32, 16), TRANSPARENT)
        _fill(im, 1, 1, 31, 14, f_out)
        _fill(im, 2, 2, 30, 13, f_mid)
        _fill(im, 3, 3, 29, 12, g_mid)
        _fill(im, 3, 3, 29, 5, g_dk)
        # Diagonal glass reflections
        for k in range(8):
            _set(im, 5 + k, 11 - k, g_hi)
            _set(im, 6 + k, 11 - k, g_hi)
            _set(im, 18 + k, 11 - k, g_hi)
        # Vertical mullion
        _fill(im, 15, 2, 17, 13, f_lo)
        # Sill
        _fill(im, 1, 13, 31, 14, s_hi)
        _fill(im, 1, 14, 31, 15, s_lo)
        return im

    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    if style == "ribbon":
        _fill(im, 0, 3, 16, 13, f_out)
        _fill(im, 0, 4, 16, 12, g_mid)
        _fill(im, 0, 4, 16, 6, g_dk)
        for x in range(2, 14, 4):
            _set(im, x, 9, g_hi)
            _set(im, x + 1, 8, g_hi)
        _fill(im, 7, 4, 9, 12, f_lo)
        _fill(im, 0, 12, 16, 13, s_hi)
        _fill(im, 0, 13, 16, 14, f_out)
    elif style == "arched":
        _fill(im, 3, 2, 13, 13, f_out)
        _fill(im, 4, 1, 12, 2, f_out)
        _fill(im, 4, 3, 12, 12, g_mid)
        _fill(im, 5, 2, 11, 3, g_dk)
        _fill(im, 4, 3, 12, 5, g_dk)
        _set(im, 6, 8, g_hi); _set(im, 7, 7, g_hi); _set(im, 8, 6, g_hi)
        _fill(im, 7, 3, 9, 12, f_mid)
        _fill(im, 2, 12, 14, 13, s_hi)
        _fill(im, 2, 13, 14, 14, s_lo)
    elif style == "shoji":
        _fill(im, 2, 2, 14, 13, f_out)
        _fill(im, 3, 3, 13, 12, rc("cream", 5) if not lit else rc("yellow", 5))
        for y in (5, 8, 10):
            _fill(im, 3, y, 13, y + 1, f_mid)
        for x in (6, 9):
            _fill(im, x, 3, x + 1, 12, f_mid)
        _fill(im, 2, 12, 14, 13, f_hi)
        _fill(im, 2, 13, 14, 14, f_out)
    elif style == "louver":
        _fill(im, 2, 2, 14, 13, f_out)
        _fill(im, 3, 3, 13, 12, f_mid)
        for y in range(4, 12, 2):
            _fill(im, 4, y, 12, y + 1, f_lo)
            _fill(im, 4, y + 1, 12, y + 2, f_hi)
        _fill(im, 2, 13, 14, 14, s_lo)
    elif style == "balcony_french":
        _fill(im, 3, 1, 13, 13, f_out)
        _fill(im, 4, 2, 12, 11, g_mid)
        _fill(im, 4, 2, 12, 4, g_dk)
        _fill(im, 7, 2, 9, 11, f_mid)
        _set(im, 5, 7, g_hi); _set(im, 6, 6, g_hi)
        # Iron/concrete balcony railing along lower half
        _fill(im, 1, 9, 15, 10, s_hi)
        _fill(im, 1, 10, 15, 14, f_out)
        for x in range(2, 15, 2):
            _fill(im, x, 10, x + 1, 13, s_hi)
        _fill(im, 1, 13, 15, 15, s_lo)
    else:  # casement
        _fill(im, 3, 2, 13, 13, f_out)
        _fill(im, 4, 3, 12, 12, g_mid)
        _fill(im, 4, 3, 12, 5, g_dk)
        _fill(im, 7, 3, 9, 12, f_mid)
        _fill(im, 4, 7, 12, 8, f_mid)
        _set(im, 5, 9, g_hi); _set(im, 6, 8, g_hi); _set(im, 10, 6, g_hi)
        _fill(im, 2, 12, 14, 13, s_hi)
        _fill(im, 2, 13, 14, 14, s_lo)
    return im


def make_door_overlay(
    frame_ramp: str,
    door_ramp: str,
    *,
    width_tiles: int = 1,
    height_tiles: int = 1,
    style: str = "glass_auto",  # "glass_auto" | "wood_panel" | "shutter" | "sliding_jp" | "arched_portal" | "steel_apt"
    canopy_ramp: str | None = None,
) -> Image.Image:
    """Create a 1x1/2x1 (16px) or 1x2/2x2/3x2/4x2 (32px, RPG-character-scale) flush entrance door overlay."""
    w = width_tiles * 16
    h = height_tiles * 16
    im = Image.new("RGBA", (w, h), TRANSPARENT)
    fr = ramp(frame_ramp)
    dr = ramp(door_ramp)
    cr = ramp(canopy_ramp) if canopy_ramp else fr
    f_out, f_lo, f_mid, f_hi = fr[0], fr[min(len(fr) - 1, 1)], fr[len(fr) // 2], fr[-1]
    d_out, d_lo, d_mid, d_hi = dr[0], dr[min(len(dr) - 1, 1)], dr[len(dr) // 2], dr[-1]
    gl = ramp("glass")

    if height_tiles >= 2:
        x0, x1 = 2, w - 2
        # Top architectural lintel / slim cornice overhang (y=0..3)
        _fill(im, x0 - 1, 0, x1 + 1, 1, cr[0])
        _fill(im, x0 - 1, 1, x1 + 1, 3, cr[min(len(cr) - 1, len(cr) // 2 + 1)])
        _fill(im, x0 - 1, 3, x1 + 1, 4, cr[0])
        # Full-height recessed stone/metal door jamb (y=4..30)
        _fill(im, x0, 4, x1, h - 1, f_out)
        _fill(im, x0 + 1, 4, x1 - 1, h - 2, f_mid)
        # Grounded stone threshold step (y=30..31)
        _fill(im, x0 - 1, h - 2, x1 + 1, h - 1, f_hi)
        _fill(im, x0 - 1, h - 1, x1 + 1, h, f_out)

        ix0, ix1 = x0 + 2, x1 - 2
        mid = w // 2
        # Transom bar divides upper fanlight/transom (y=5..9) from tall 20px RPG door leaves (y=11..29)
        if style == "glass_auto":
            # Illuminated upper transom glass (y=5..9)
            _fill(im, ix0, 5, ix1, 9, gl[2])
            _fill(im, ix0, 5, ix1, 6, gl[1])
            for k in range(3):
                if ix0 + 1 + k < ix1:
                    _set(im, ix0 + 1 + k, 8 - k, gl[5])
                if width_tiles >= 2 and mid + 2 + k < ix1:
                    _set(im, mid + 2 + k, 8 - k, gl[5])
            # Transom bar (y=9..11)
            _fill(im, ix0, 9, ix1, 10, f_out)
            _fill(im, ix0, 10, ix1, 11, f_hi)
            # Tall glass automatic sliding doors (y=11..29 = 19px tall leaf, total opening 25px!)
            _fill(im, ix0, 11, ix1, h - 2, gl[2])
            _fill(im, ix0, 11, ix1, 13, gl[1])
            # Bottom kickplate strip on glass door (y=26..29)
            _fill(im, ix0, h - 5, ix1, h - 2, f_lo)
            _fill(im, ix0, h - 5, ix1, h - 4, f_hi)
            if width_tiles >= 2:
                _fill(im, mid - 1, 5, mid + 1, h - 2, f_mid)
                _fill(im, mid, 11, mid + 1, h - 2, f_out)
                # Twin vertical brushed-metal pull bars (y=17..23)
                _fill(im, mid - 3, 17, mid - 2, 23, f_hi)
                _fill(im, mid + 2, 17, mid + 3, 23, f_hi)
            else:
                _fill(im, ix1 - 3, 18, ix1 - 2, 23, f_hi)
            # Crisp 45-degree specular glass shine across tall panes
            for k in range(8):
                if ix0 + 2 + k < (mid - 2 if width_tiles >= 2 else ix1 - 1):
                    _set(im, ix0 + 2 + k, 22 - k, gl[5])
                if width_tiles >= 2 and mid + 2 + k < ix1 - 1:
                    _set(im, mid + 2 + k, 22 - k, gl[5])
        elif style == "sliding_jp":
            # Upper kumiko wood lattice transom (y=5..9)
            _fill(im, ix0, 5, ix1, 9, d_lo)
            for gx in range(ix0 + 1, ix1 - 1, 3):
                _fill(im, gx, 6, min(gx + 2, ix1 - 1), 8, rc("cream", 4))
            _fill(im, ix0, 9, ix1, 10, d_out)
            _fill(im, ix0, 10, ix1, 11, d_hi)
            # Tall sliding timber shoji doors (y=11..29)
            _fill(im, ix0, 11, ix1, h - 2, d_mid)
            for gx in range(ix0 + 1, ix1 - 1, 4):
                _fill(im, gx, 12, min(gx + 3, ix1 - 1), 23, rc("cream", 5))
                _fill(im, gx, 15, min(gx + 3, ix1 - 1), 16, d_lo)
                _fill(im, gx, 19, min(gx + 3, ix1 - 1), 20, d_lo)
            # Lower solid cedar kick panel (y=24..29)
            _fill(im, ix0, 24, ix1, h - 2, d_lo)
            _fill(im, ix0, 24, ix1, 25, d_hi)
            if width_tiles >= 2:
                _fill(im, mid - 1, 11, mid + 1, h - 2, d_out)
                _set(im, mid - 2, 20, d_out)
                _set(im, mid + 1, 20, d_out)
            else:
                _set(im, ix1 - 2, 20, d_out)
        elif style == "shutter":
            # Deep top roll-up shutter drum housing (y=4..8)
            _fill(im, ix0, 4, ix1, 8, f_lo)
            _fill(im, ix0, 5, ix1, 6, f_hi)
            _fill(im, ix0, 8, ix1, 9, f_out)
            # Tall corrugated rolling shutter slats (y=9..29)
            _fill(im, ix0, 9, ix1, h - 2, d_mid)
            for y in range(10, h - 3, 2):
                _fill(im, ix0, y, ix1, y + 1, d_lo)
            _fill(im, ix0, h - 4, ix1, h - 2, d_hi)
            _fill(im, mid - 2, h - 4, mid + 2, h - 3, d_out)
        elif style == "arched_portal":
            # Grand arched tympanum / stone fanlight (y=4..10)
            _fill(im, ix0, 4, ix1, 10, f_lo)
            _fill(im, ix0 + 2, 5, ix1 - 2, 10, gl[2])
            _fill(im, ix0 + 4, 4, ix1 - 4, 6, gl[3])
            _fill(im, mid, 4, mid + 1, 10, f_hi)
            _fill(im, ix0, 10, ix1, 11, f_out)
            _fill(im, ix0, 11, ix1, 12, f_hi)
            # Tall carved double/single portal doors (y=12..29)
            _fill(im, ix0, 12, ix1, h - 2, d_mid)
            if width_tiles >= 2:
                _fill(im, mid - 1, 12, mid + 1, h - 2, d_out)
                for px0, px1 in ((ix0 + 1, mid - 2), (mid + 2, ix1 - 1)):
                    if px1 - px0 >= 3:
                        _fill(im, px0, 14, px1, 20, d_hi)
                        _fill(im, px0 + 1, 15, px1 - 1, 19, d_lo)
                        _fill(im, px0, 22, px1, 28, d_lo)
                _set(im, mid - 2, 21, rc("yellow", 5))
                _set(im, mid + 1, 21, rc("yellow", 5))
            else:
                _fill(im, ix0 + 1, 14, ix1 - 1, 20, d_hi)
                _fill(im, ix0 + 1, 22, ix1 - 1, 28, d_lo)
                _set(im, ix1 - 2, 21, rc("yellow", 5))
        else:  # wood_panel / steel_apt
            # Transom light above residential door (y=5..9)
            _fill(im, ix0, 5, ix1, 9, gl[3] if style == "wood_panel" else gl[2])
            _fill(im, ix0, 5, ix1, 6, gl[1])
            _fill(im, ix0, 9, ix1, 10, f_out)
            _fill(im, ix0, 10, ix1, 11, f_hi)
            # Tall paneled wood/steel entrance door (y=11..29)
            _fill(im, ix0, 11, ix1, h - 2, d_mid)
            if width_tiles >= 2:
                _fill(im, mid - 1, 11, mid + 1, h - 2, d_out)
                for px0, px1 in ((ix0 + 1, mid - 2), (mid + 2, ix1 - 1)):
                    if px1 - px0 >= 3:
                        _fill(im, px0, 13, px1, 19, d_hi if style == "wood_panel" else gl[3])
                        _fill(im, px0, 21, px1, 28, d_lo)
                _set(im, mid - 2, 20, rc("yellow", 5))
                _set(im, mid + 1, 20, rc("yellow", 5))
            else:
                _fill(im, ix0 + 1, 13, ix1 - 1, 19, d_hi if style == "wood_panel" else gl[3])
                _fill(im, ix0 + 1, 21, ix1 - 1, 28, d_lo)
                _set(im, ix1 - 2, 20, rc("yellow", 5))
        return im

    x0, x1 = 2, w - 2
    # Outer recessed jamb
    _fill(im, x0, 1, x1, 16, f_out)
    _fill(im, x0 + 1, 2, x1 - 1, 15, f_mid)
    # Threshold step at bottom
    _fill(im, x0 - 1, 14, x1 + 1, 15, f_hi)
    _fill(im, x0 - 1, 15, x1 + 1, 16, f_out)

    if style == "glass_auto":
        _fill(im, x0 + 2, 3, x1 - 2, 14, gl[2])
        _fill(im, x0 + 2, 3, x1 - 2, 5, gl[1])
        mid = w // 2
        _fill(im, mid - 1, 3, mid + 1, 14, f_mid)
        for k in range(5):
            _set(im, x0 + 3 + k, 10 - k, gl[5])
            if width_tiles >= 2:
                _set(im, mid + 2 + k, 10 - k, gl[5])
    elif style == "sliding_jp":
        _fill(im, x0 + 2, 3, x1 - 2, 14, d_mid)
        for gx in range(x0 + 3, x1 - 3, 3):
            _fill(im, gx, 4, gx + 2, 11, rc("cream", 4))
            _fill(im, gx, 7, gx + 2, 8, d_lo)
        _fill(im, w // 2, 3, w // 2 + 1, 14, d_out)
    elif style == "shutter":
        _fill(im, x0 + 2, 3, x1 - 2, 14, d_mid)
        for y in range(4, 14, 2):
            _fill(im, x0 + 2, y, x1 - 2, y + 1, d_lo)
        _fill(im, x0 + 2, 12, x1 - 2, 14, d_hi)
    elif style == "arched_portal":
        _fill(im, x0 + 2, 4, x1 - 2, 14, d_mid)
        _fill(im, x0 + 3, 3, x1 - 3, 4, d_lo)
        _fill(im, w // 2, 3, w // 2 + 1, 14, d_out)
        _set(im, w // 2 - 2, 9, rc("yellow", 4))
        _set(im, w // 2 + 2, 9, rc("yellow", 4))
    else:  # wood_panel / steel_apt
        _fill(im, x0 + 2, 3, x1 - 2, 14, d_mid)
        _fill(im, x0 + 3, 4, x1 - 3, 8, d_hi if style == "wood_panel" else gl[3])
        _fill(im, x0 + 3, 9, x1 - 3, 13, d_lo)
        _set(im, x1 - 4, 9, rc("yellow", 4))

    # Entrance overhang canopy along top 3px
    _fill(im, x0 - 1, 0, x1 + 1, 1, cr[0])
    _fill(im, x0 - 1, 1, x1 + 1, 3, cr[min(len(cr) - 1, len(cr) // 2 + 1)])
    _fill(im, x0 - 1, 3, x1 + 1, 4, cr[0])
    return im


def make_awning_overlay(
    color_ramp: str,
    stripe_ramp: str = "white",
    *,
    width_tiles: int = 2,
    striped: bool = True,
) -> Image.Image:
    """Create a 3/4 sloped shopfront awning (16*W x 16) anchored in the lower-middle of a cell."""
    w = width_tiles * 16
    im = Image.new("RGBA", (w, 16), TRANSPARENT)
    cr = ramp(color_ramp)
    sr = ramp(stripe_ramp)
    c_out, c_lo, c_mid, c_hi = cr[0], cr[min(len(cr) - 1, 1)], cr[len(cr) // 2], cr[-1]
    s_lo, s_hi = sr[min(len(sr) - 1, 2)], sr[-1]

    # Sloped canopy y=4..12 with scalloped valance + cast shadow y=13..15
    _fill(im, 1, 4, w - 1, 5, c_out)
    for y in range(5, 11):
        for x in range(1, w - 1):
            is_stripe = striped and ((x // 3) % 2 == 1)
            if y == 5:
                col = s_hi if is_stripe else c_hi
            elif y >= 9:
                col = s_lo if is_stripe else c_lo
            else:
                col = s_hi if is_stripe else c_mid
            im.putpixel((x, y), col)
    # Scalloped fringe y=11..12
    for x in range(1, w - 1):
        im.putpixel((x, 11), c_out if x % 3 == 0 else (s_lo if (striped and (x // 3) % 2 == 1) else c_lo))
    _fill(im, 2, 12, w - 2, 13, rc("ink", 1))
    return im


def make_rooftop_prop(
    kind: str,  # "hvac" | "water_tank" | "solar" | "chimney" | "penthouse_2x2" | "antenna_unit" | "sat_dish" | "skylight_2x1" | "heli_pad_3x3"
    main_ramp: str = "steel",
    accent_ramp: str = "concrete",
) -> Image.Image:
    """Create a grounded 3/4 rooftop equipment unit (never floating — has base shadow)."""
    mr = ramp(main_ramp)
    ar = ramp(accent_ramp)
    m_out, m_lo, m_mid, m_hi, m_top = mr[0], mr[min(len(mr) - 1, 1)], mr[len(mr) // 2], mr[min(len(mr) - 1, max(2, len(mr) - 2))], mr[-1]
    a_out, a_mid, a_hi = ar[0], ar[len(ar) // 2], ar[-1]

    if kind == "hvac":
        im = Image.new("RGBA", (16, 16), TRANSPARENT)
        _fill(im, 2, 4, 14, 14, m_out)
        _fill(im, 3, 5, 13, 9, m_top)   # 3/4 top face
        _fill(im, 3, 9, 13, 13, m_mid)  # front face
        _fill(im, 5, 6, 11, 8, m_lo)    # top fan grille
        for gx in (5, 7, 9, 11):
            _set(im, gx, 10, m_out); _set(im, gx, 11, m_out)
        return im
    if kind == "water_tank":
        im = Image.new("RGBA", (16, 16), TRANSPARENT)
        # Grounded steel legs + cylindrical tank top
        _fill(im, 4, 12, 6, 15, m_out)
        _fill(im, 10, 12, 12, 15, m_out)
        _fill(im, 3, 2, 13, 13, a_out)
        _fill(im, 4, 3, 12, 7, a_hi)
        _fill(im, 4, 7, 12, 12, a_mid)
        _fill(im, 4, 9, 12, 10, m_lo)
        return im
    if kind == "solar":
        im = Image.new("RGBA", (32, 16), TRANSPARENT)
        gl = ramp("blue")
        _fill(im, 2, 3, 30, 14, m_out)
        _fill(im, 3, 4, 29, 12, gl[2])
        for x in range(6, 29, 4):
            _fill(im, x, 4, x + 1, 12, gl[4])
        _fill(im, 3, 8, 29, 9, gl[4])
        _fill(im, 3, 4, 29, 5, gl[5])
        _fill(im, 4, 12, 28, 14, m_lo)
        return im
    if kind == "chimney":
        im = Image.new("RGBA", (16, 16), TRANSPARENT)
        _fill(im, 4, 2, 12, 15, m_out)
        _fill(im, 5, 3, 11, 7, m_hi)
        _fill(im, 6, 4, 10, 6, rc("ink", 0))
        _fill(im, 5, 7, 11, 14, m_mid)
        _fill(im, 5, 11, 11, 12, m_lo)
        return im
    if kind == "sat_dish":
        im = Image.new("RGBA", (16, 16), TRANSPARENT)
        _fill(im, 6, 10, 10, 15, m_out)
        _fill(im, 7, 11, 9, 14, m_mid)
        _fill(im, 3, 3, 12, 11, a_out)
        _fill(im, 4, 4, 11, 10, a_hi)
        _fill(im, 5, 5, 10, 9, a_mid)
        _set(im, 9, 5, m_out); _set(im, 10, 4, m_hi)
        return im
    if kind == "antenna_unit":
        im = Image.new("RGBA", (16, 16), TRANSPARENT)
        # Grounded base box + continuous mast (no floating pixels!)
        _fill(im, 4, 9, 12, 15, m_out)
        _fill(im, 5, 10, 11, 12, m_hi)
        _fill(im, 5, 12, 11, 14, m_mid)
        _fill(im, 7, 1, 9, 10, m_out)
        _fill(im, 8, 2, 9, 10, m_hi)
        _fill(im, 5, 3, 11, 4, m_mid)
        _fill(im, 6, 6, 10, 7, m_mid)
        _set(im, 7, 1, rc("red", 4))
        return im
    if kind == "skylight_2x1":
        im = Image.new("RGBA", (32, 16), TRANSPARENT)
        gl = ramp("glass")
        _fill(im, 2, 3, 30, 14, m_out)
        _fill(im, 3, 4, 29, 13, gl[4])
        _fill(im, 3, 4, 29, 6, gl[5])
        for x in (9, 15, 22):
            _fill(im, x, 4, x + 2, 13, m_mid)
        _fill(im, 3, 11, 29, 13, m_lo)
        return im
    if kind == "penthouse_2x2":
        im = Image.new("RGBA", (32, 32), TRANSPARENT)
        _fill(im, 2, 3, 30, 30, m_out)
        _fill(im, 3, 4, 29, 15, m_top)  # deep 3/4 roof deck
        _fill(im, 4, 5, 28, 14, m_hi)
        _fill(im, 5, 6, 27, 13, a_mid)
        _fill(im, 3, 15, 29, 29, a_hi)  # front facade
        _fill(im, 3, 15, 29, 17, m_lo)
        _fill(im, 11, 19, 21, 29, m_out)  # access door
        _fill(im, 12, 20, 20, 28, m_mid)
        _fill(im, 5, 20, 9, 24, rc("glass", 3))
        _fill(im, 23, 20, 27, 24, rc("glass", 3))
        return im
    # heli_pad_3x3
    im = Image.new("RGBA", (48, 48), TRANSPARENT)
    _fill(im, 4, 4, 44, 44, m_lo)
    _fill(im, 6, 6, 42, 42, rc("asphalt", 2))
    # Yellow circle border + H
    yc = rc("yellow", 4)
    _fill(im, 10, 8, 38, 10, yc); _fill(im, 10, 38, 38, 40, yc)
    _fill(im, 8, 10, 10, 38, yc); _fill(im, 38, 10, 40, 38, yc)
    _fill(im, 17, 15, 20, 33, rc("white", 6))
    _fill(im, 28, 15, 31, 33, rc("white", 6))
    _fill(im, 20, 22, 28, 25, rc("white", 6))
    return im


def make_sign_overlay(
    bg_ramp: str,
    text_ramp: str = "white",
    *,
    width_tiles: int = 2,
    height_tiles: int = 1,
    vertical: bool = False,
) -> Image.Image:
    """Create a crisp modern signboard/neon fascia overlay (horizontal or vertical)."""
    w, h = width_tiles * 16, height_tiles * 16
    im = Image.new("RGBA", (w, h), TRANSPARENT)
    br = ramp(bg_ramp)
    tr = ramp(text_ramp)
    b_out, b_mid, b_hi = br[0], br[len(br) // 2], br[-1]
    t_hi = tr[-1]

    if vertical:
        _fill(im, 3, 1, w - 3, h - 1, b_out)
        _fill(im, 4, 2, w - 4, h - 2, b_mid)
        _fill(im, 4, 2, w - 4, 3, b_hi)
        for y in range(4, h - 4, 4):
            _fill(im, 6, y, w - 6, y + 2, t_hi)
    else:
        _fill(im, 1, 3, w - 1, h - 3, b_out)
        _fill(im, 2, 4, w - 2, h - 4, b_mid)
        _fill(im, 2, 4, w - 2, 5, b_hi)
        # Abstract glyph blocks (no brand logos, crisp pixel rhythm)
        for x in range(4, w - 5, 4):
            _fill(im, x, 6, x + 2, h - 6, t_hi)
            if x + 2 < w - 4:
                _set(im, x + 2, 7, t_hi)
    return im


# Re-export RAMPS_HEX for quick checks
from .modern2000_lib import RAMPS_HEX  # noqa: E402
