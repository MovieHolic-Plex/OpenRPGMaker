#!/usr/bin/env python3
"""S4 — Murim-Wuxia Wave 1+2 Multilingual Signboard Retrofit & 6 Korean Plaque Overlays.

Stages ALL retrofitted base sprites (from g27, g28, g29, g30, g32) + 6 modular
traditional wooden plaque overlays (`mu-sign-ko-*.png`, 48x16 = 3x1 tiles,
`type: "sign_overlay", "hang": true`) inside `tempfile.TemporaryDirectory()`,
verifies `pv=0, av=0, #000000=0` against `harness/object-gen-v2/palettes/murim-wuxia.json`
plus unpinned empty-cell invariants, and installs into `tiledata/murim-wuxia/ogv2-w12/pieces/`.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-gold-w12"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
import g27_murim_buildings_a as g27  # noqa: E402
import g28_murim_buildings_b as g28  # noqa: E402
import g29_murim_market_props as g29  # noqa: E402
import g30_murim_sect_structures as g30  # noqa: E402
import g32_murim_interiors_b as g32  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
PIECES_DIR = ROOT / "tiledata" / "murim-wuxia" / "ogv2-w12" / "pieces"

Color = tuple[int, int, int, int]
CLEAR: Color = (0, 0, 0, 0)
R = g27.R
C = g27.C


# ==============================================================================
# Crisp Hand-Sculpted Korean Hangul Plaque Calligraphy Glyphs (9x10..12 & 7..8x10)
# '2' = sunlit top-left gold chisel bevel, '1' = rich gilded stroke body
# ==============================================================================
KO_GLYPHS: dict[str, tuple[int, list[str]]] = {
    # --- 1. 용문표국 (mu-sign-ko-escort-hq, 4x 9px + 3x 2px = 42px) ---
    "용": (3, [
        "..22111..",
        ".21...11.",
        "..11111..",
        "..21.21..",
        "221111111",
        ".........",
        "..22111..",
        ".21...11.",
        ".11...11.",
        "..11111..",
    ]),
    "문": (3, [
        ".2211111.",
        ".11...11.",
        ".1111111.",
        ".........",
        "221111111",
        "....11...",
        ".21.11...",
        ".11......",
        ".11......",
        ".1111111.",
    ]),
    "표": (3, [
        ".2211111.",
        "..21.21..",
        "..11.11..",
        "..11.11..",
        ".2211111.",
        ".........",
        "..21.21..",
        "..11.11..",
        "221111111",
        ".........",
    ]),
    "국": (3, [
        ".2211111.",
        "......11.",
        "......11.",
        ".........",
        "221111111",
        "....11...",
        ".........",
        ".2211111.",
        "......11.",
        "......11.",
    ]),

    # --- 2. 태백객잔 (mu-sign-ko-grand-inn, 4x 9px + 3x 2px = 42px) ---
    "태": (3, [
        ".....2.21",
        "2211.1.11",
        "11...1.11",
        "11...1.11",
        "2111.1111",
        "11...1.11",
        "11...1.11",
        "11...1.11",
        "1111.1.11",
        ".....1.11",
    ]),
    "백": (3, [
        "2..1.2.21",
        "1..1.1.11",
        "2111.1111",
        "1..1.1.11",
        "1..1.1.11",
        "1111.1.11",
        ".........",
        ".2211111.",
        "......11.",
        "......11.",
    ]),
    "객": (3, [
        ".....2.21",
        "2211.1.11",
        "..11.1.11",
        "..11.1111",
        ".11..1.11",
        "11...1.11",
        ".........",
        ".2211111.",
        "......11.",
        "......11.",
    ]),
    "잔": (3, [
        "......21.",
        "22111.11.",
        "..21..11.",
        ".1.1..111",
        "1...1.11.",
        "1...1.11.",
        "......11.",
        ".21......",
        ".11......",
        ".1111111.",
    ]),

    # --- 3. 취홍루 (mu-sign-ko-courtesan-pavilion, 3x 9px + 2x 2px = 31px) ---
    "취": (3, [
        "..21...21",
        "221111.11",
        "..21...11",
        ".1..1..11",
        ".......11",
        "221111.11",
        "..21...11",
        "..11...11",
        "..11...11",
        ".......11",
    ]),
    "홍": (2, [
        "...211...",
        ".2211111.",
        ".........",
        "..22111..",
        ".21...11.",
        "..11111..",
        "....21...",
        "221111111",
        ".........",
        "..22111..",
        ".21...11.",
        "..11111..",
    ]),
    "루": (3, [
        ".2211111.",
        "......11.",
        ".2211111.",
        ".21......",
        ".1111111.",
        ".........",
        "221111111",
        "....11...",
        "....11...",
        "....11...",
    ]),

    # --- 4. 귀시암방 (mu-sign-ko-black-market, 4x 9px + 3x 2px = 42px) ---
    "귀": (3, [
        "221111.21",
        "....11.11",
        "....11.11",
        "....11.11",
        ".......11",
        "221111.11",
        "..21...11",
        "..11...11",
        "..11...11",
        ".......11",
    ]),
    "시": (3, [
        ".......21",
        "..21...11",
        "..11...11",
        ".2111..11",
        ".11.1..11",
        "21..11.11",
        "11...1.11",
        "1....1.11",
        ".......11",
        ".......11",
    ]),
    "암": (3, [
        ".221..21.",
        "21..1.11.",
        "11..1.111",
        "11..1.11.",
        ".111..11.",
        "......11.",
        ".2211111.",
        ".11...11.",
        ".11...11.",
        ".1111111.",
    ]),
    "방": (3, [
        "21..1.21.",
        "11..1.11.",
        "21111.111",
        "11..1.11.",
        "11111.11.",
        "......11.",
        "..22111..",
        ".21...11.",
        ".11...11.",
        "..11111..",
    ]),

    # --- 5. 약왕당 (mu-sign-ko-medicine-hall, 3x 9px + 2x 3px = 33px) ---
    "약": (3, [
        ".221..21.",
        "21..1.111",
        "11..1.11.",
        "11..1.11.",
        ".111..111",
        "......11.",
        ".2211111.",
        "......11.",
        "......11.",
        "......11.",
    ]),
    "왕": (2, [
        ".2211.21.",
        "21..1.11.",
        ".1111.111",
        "......111",
        "..21..11.",
        "22111.11.",
        ".........",
        "..22111..",
        ".21...11.",
        ".11...11.",
        "..11111..",
    ]),
    "당": (3, [
        "22111.21.",
        "11....11.",
        "11....111",
        "11....11.",
        "11111.11.",
        ".........",
        "..22111..",
        ".21...11.",
        ".11...11.",
        "..11111..",
    ]),

    # --- 6. 천하제일문 (mu-sign-ko-shanmen, 8+1+8+1+8+1+7+1+7 = 42px) ---
    "천_8": (3, [
        "..21..21",
        "22111.11",
        ".211..11",
        ".1.1.211",
        "1...1.11",
        "......11",
        ".21.....",
        ".11.....",
        ".1111111",
        "........",
    ]),
    "하_8": (3, [
        ".21..21.",
        "2111.11.",
        ".....11.",
        ".21..111",
        "2..1.111",
        "1..1.11.",
        "1..1.11.",
        ".11..11.",
        ".....11.",
        "........",
    ]),
    "제_8": (3, [
        "....2.21",
        "211.1.11",
        ".21.1.11",
        ".1.21.11",
        "2.1.1.11",
        "1.1.1.11",
        "1.1.1.11",
        "....1.11",
        "......11",
        "........",
    ]),
    "일_7": (3, [
        ".21..21",
        "2..1.11",
        "1..1.11",
        ".11..11",
        ".....11",
        "2211111",
        ".....11",
        "2211111",
        "21.....",
        "1111111",
    ]),
    "문_7": (3, [
        ".22111.",
        ".1...1.",
        ".11111.",
        ".......",
        "2211111",
        "...11..",
        ".2111..",
        ".11....",
        ".11....",
        ".111111",
    ]),
}


def build_ko_plaque(
    glyph_keys: list[str],
    *,
    spacing: int,
    frame_ramp: str,
    cornice_ramp: str,
    trim_hi: Color,
    trim_mid: Color,
    trim_lo: Color,
    bg_a: Color,
    bg_b: Color,
    fg_hi: Color,
    fg_body: Color,
    fg_shadow: Color,
    wing_style: str | None = None,
) -> g27.Canvas:
    """Sculpt a 48x16 carved East Asian wooden plaque (`匾額`) with 3/4 cornice & Hangul."""
    cv = g27.Canvas(48, 16)

    # 1. Outer carved wooden plaque body (chamfered 1px corners for authentic sculpted silhouette)
    cv.rect(1, 0, 46, 15, C(frame_ramp, 0))
    cv.rect(0, 1, 47, 14, C(frame_ramp, 0))
    # 3/4 sunlit top wooden cornice lip
    cv.hline(2, 45, 0, C(cornice_ramp, 4))
    cv.px_c = cv.p
    cv.p(1, 0, C(frame_ramp, 0))
    cv.p(46, 0, C(frame_ramp, 0))

    # Gilded inner molding frame (x=1..46, y=1..14)
    cv.hline(1, 46, 1, trim_mid)
    cv.hline(3, 44, 1, trim_hi)
    cv.hline(1, 46, 14, trim_lo)
    cv.vline(1, 1, 14, trim_mid)
    cv.vline(46, 1, 14, trim_lo)

    # Corner brass cloud-ear bosses
    for sx, sy in ((1, 1), (46, 1), (1, 14), (46, 14), (2, 1), (45, 1)):
        cv.p(sx, sy, trim_hi if sy == 1 else trim_mid)

    # 2. Recessed dark lacquered tablet board (x=2..45, y=2..13)
    for y in range(2, 14):
        for x in range(2, 46):
            cv.p(x, y, bg_a if (x + y * 2) % 5 != 0 else bg_b)

    # Optional side wing filigree for 3-syllable plaques (x=3..6 and x=41..44)
    if wing_style == "peony":
        wing = [
            ".pP.",
            "pRYp",
            ".pP.",
            ".ff.",
        ]
        w_leg = {"P": C("pink", 5), "p": C("pink", 3), "R": C("red", 4), "Y": C("orange", 5), "f": C("foliage", 4)}
        for ox in (3, 41):
            for ry, rstr in enumerate(wing):
                for rx, ch in enumerate(rstr):
                    if ch in w_leg:
                        cv.p(ox + rx, 6 + ry, w_leg[ch])
    elif wing_style == "jade":
        wing = [
            ".yY.",
            ".tT.",
            "tWTd",
            ".td.",
        ]
        w_leg = {"Y": C("orange", 5), "y": C("orange", 4), "W": C("white", 6), "T": C("teal", 4), "t": C("teal", 5), "d": C("teal", 2)}
        for ox in (3, 41):
            for ry, rstr in enumerate(wing):
                for rx, ch in enumerate(rstr):
                    if ch in w_leg:
                        cv.p(ox + rx, 6 + ry, w_leg[ch])

    # 3. Center and render crisp Hangul calligraphy strokes + 1px drop shadow
    widths = [len(KO_GLYPHS[k][1][0]) for k in glyph_keys]
    total_w = sum(widths) + spacing * (len(glyph_keys) - 1)
    gx = (48 - total_w) // 2

    for k, gw in zip(glyph_keys, widths):
        oy, rows = KO_GLYPHS[k]
        assert all(len(r) == gw for r in rows), f"Width mismatch in {k}"
        # Pass 1: 1px carved relief shadow (clamped inside inner tablet y <= 13, x <= 45)
        for ry, row in enumerate(rows):
            for rx, ch in enumerate(row):
                if ch != ".":
                    sx, sy = gx + rx + 1, oy + ry + 1
                    if 2 <= sx <= 45 and 2 <= sy <= 13:
                        cv.p(sx, sy, fg_shadow)
        # Pass 2: Sunlit bevel ('2') + rich stroke body ('1')
        for ry, row in enumerate(rows):
            for rx, ch in enumerate(row):
                if ch == "2":
                    cv.p(gx + rx, oy + ry, fg_hi)
                elif ch == "1":
                    is_tl = (ry == 0 or rows[ry - 1][rx] == ".") and (rx == 0 or row[rx - 1] == ".")
                    cv.p(gx + rx, oy + ry, fg_hi if is_tl else fg_body)
        gx += gw + spacing

    return cv


SIGN_OVERLAY_BUILDERS = [
    (
        "mu-sign-ko-escort-hq.png",
        lambda: build_ko_plaque(
            ["용", "문", "표", "국"],
            spacing=2,
            frame_ramp="red",
            cornice_ramp="red",
            trim_hi=C("orange", 5),
            trim_mid=C("orange", 4),
            trim_lo=C("cha", 4),
            bg_a=C("kuro", 0),
            bg_b=C("kuro", 1),
            fg_hi=C("orange", 5),
            fg_body=C("orange", 4),
            fg_shadow=C("darkwood", 0),
        ),
    ),
    (
        "mu-sign-ko-grand-inn.png",
        lambda: build_ko_plaque(
            ["태", "백", "객", "잔"],
            spacing=2,
            frame_ramp="wood",
            cornice_ramp="cedar",
            trim_hi=C("orange", 5),
            trim_mid=C("cha", 6),
            trim_lo=C("cha", 4),
            bg_a=C("darkwood", 0),
            bg_b=C("darkwood", 1),
            fg_hi=C("orange", 5),
            fg_body=C("cha", 7),
            fg_shadow=C("wood", 0),
        ),
    ),
    (
        "mu-sign-ko-courtesan-pavilion.png",
        lambda: build_ko_plaque(
            ["취", "홍", "루"],
            spacing=2,
            frame_ramp="aka",
            cornice_ramp="pink",
            trim_hi=C("orange", 5),
            trim_mid=C("orange", 4),
            trim_lo=C("aka", 4),
            bg_a=C("kuro", 0),
            bg_b=C("maple", 0),
            fg_hi=C("white", 6),
            fg_body=C("orange", 5),
            fg_shadow=C("maple", 1),
            wing_style="peony",
        ),
    ),
    (
        "mu-sign-ko-black-market.png",
        lambda: build_ko_plaque(
            ["귀", "시", "암", "방"],
            spacing=2,
            frame_ramp="darkwood",
            cornice_ramp="ibushi",
            trim_hi=C("teal", 4),
            trim_mid=C("cha", 5),
            trim_lo=C("cha", 2),
            bg_a=C("kuro", 0),
            bg_b=C("ink", 0),
            fg_hi=C("teal", 5),
            fg_body=C("cha", 6),
            fg_shadow=C("darkwood", 0),
        ),
    ),
    (
        "mu-sign-ko-medicine-hall.png",
        lambda: build_ko_plaque(
            ["약", "왕", "당"],
            spacing=2,
            frame_ramp="midori",
            cornice_ramp="teal",
            trim_hi=C("orange", 5),
            trim_mid=C("orange", 4),
            trim_lo=C("cha", 4),
            bg_a=C("darkwood", 0),
            bg_b=C("midori", 0),
            fg_hi=C("orange", 5),
            fg_body=C("orange", 4),
            fg_shadow=C("wood", 0),
            wing_style="jade",
        ),
    ),
    (
        "mu-sign-ko-shanmen.png",
        lambda: build_ko_plaque(
            ["천_8", "하_8", "제_8", "일_7", "문_7"],
            spacing=1,
            frame_ramp="wood",
            cornice_ramp="red",
            trim_hi=C("orange", 5),
            trim_mid=C("orange", 4),
            trim_lo=C("cha", 4),
            bg_a=C("navy", 0),
            bg_b=C("navy", 1),
            fg_hi=C("orange", 5),
            fg_body=C("orange", 4),
            fg_shadow=C("ink", 0),
        ),
    ),
]


def stage_and_install(preview_4x_dir: Path | None = None) -> int:
    allowed = load_palette(PALETTE_PATH)
    pal_g29 = g29.PaletteBank(PALETTE_PATH)
    pal_g30, _ = g30.load_palette(PALETTE_PATH)
    pal_g32 = g32.PaletteBank(PALETTE_PATH)

    with tempfile.TemporaryDirectory(prefix="ogv2_s4_murim_") as tmp_str:
        tmp = Path(tmp_str)
        staged: list[Path] = []

        # 1. Stage retrofitted g27 buildings (4 sprites + unpinned cell check)
        for fname, builder, expected in g27.BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected
            g27._check_unpinned_cells(fname, cv)
            p = tmp / fname
            cv.save(p)
            staged.append(p)

        # 2. Stage retrofitted g28 buildings & dock (3 modified sprites)
        for fname, builder, expected in [
            ("mu-w12-herb-drying-pavilion.png", g28.build_herb_drying_pavilion, (96, 96)),
            ("mu-w12-river-ferry-dock.png", g28.build_river_ferry_dock, (96, 64)),
            ("mu-w12-sutra-pagoda.png", g28.build_sutra_pagoda, (96, 144)),
        ]:
            cv = builder()
            assert (cv.w, cv.h) == expected
            p = tmp / fname
            cv.save(p)
            staged.append(p)

        # 3. Stage retrofitted g29 stalls & wine-jar pyramid (3 sprites)
        for fname, img in [
            ("mu-w12-tea-stall-canopy.png", g29.build_tea_stall_canopy(pal_g29)),
            ("mu-w12-diviner-stall.png", g29.build_diviner_stall(pal_g29)),
            ("mu-w12-wine-jar-pyramid.png", g29.build_wine_jar_pyramid(pal_g29)),
        ]:
            p = tmp / fname
            img.save(p, format="PNG")
            staged.append(p)

        # 4. Stage retrofitted g30 sword-graveyard (1 sprite)
        cv_sw = g30.build_sword_graveyard(pal_g30)
        p_sw = tmp / "mu-w12-sword-graveyard.png"
        cv_sw.img.save(p_sw, format="PNG")
        staged.append(p_sw)

        # 5. Stage retrofitted g32 calligraphy-wall -> twin-dragons scroll wall (1 sprite)
        cv_cw = g32.build_calligraphy_wall(pal_g32)
        p_cw = tmp / "mu-w12-in-calligraphy-wall.png"
        cv_cw.to_image().save(p_cw, format="PNG")
        staged.append(p_cw)

        # 6. Stage 6 modular Korean wooden plaque overlays (48x16)
        for fname, builder in SIGN_OVERLAY_BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == (48, 16)
            p = tmp / fname
            cv.save(p)
            staged.append(p)

        # 7. Verify EVERY staged PNG strictly before copying!
        for p in staged:
            rep = verify_sprite(p, allowed, forbid_pure_black=True)
            if not rep.ok:
                raise RuntimeError(f"Verification failed for {p.name}: {rep.errors}")
            print(
                f"[PASS] {p.name:34s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels}"
            )

        # 8. Copy verified PNGs into tiledata/murim-wuxia/ogv2-w12/pieces/
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        for p in staged:
            shutil.copy2(p, PIECES_DIR / p.name)

        # 9. Optional 4x NEAREST preview contact boards for visual QA
        if preview_4x_dir is not None:
            preview_4x_dir.mkdir(parents=True, exist_ok=True)
            for p in staged:
                im = Image.open(p).convert("RGBA")
                im4 = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
                im4.save(preview_4x_dir / p.name, format="PNG")

    print(f"Installed {len(staged)} verified PNGs into {PIECES_DIR}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--preview-4x-dir", type=Path, default=None)
    args = ap.parse_args()
    return stage_and_install(args.preview_4x_dir)


if __name__ == "__main__":
    raise SystemExit(main())
