#!/usr/bin/env python3
"""Wild-Frontier 16-Region BoTW/TotK Cliff & Hill Families — Gold-Standard 3D Sculpted Pixel Craft.

Upgrades ALL cliff families to `pilot_gen_b2_cliffs.py` (`limestone-plateau`) sculpted 3D faceted rock quality
(100% locked to `fable-city.json`: pv=0, av=0, #000000=0px, strict binary alpha 0|255):
  - Zero thin 1px wireframe boxes — every cliff uses organic scalloped overhangs or sculpted 3px coping!
  - Multi-course staggered 3D faceted rock blocks with true top-left sunlight, warm/cool facet planes,
    deep horizontal bedding undercuts, and unmistakable BoTW/TotK regional craft!
  - Covers ALL 16 iconic Hyrule & TotK regions (preserving `limestone-plateau` original 24 PNGs untouched!):
     1. `limestone-plateau` (Great Plateau — 8 new L-corner/wide-stair enhancements)
     2. `grassy-earth`      (Hyrule Field / Hateno rolling grassy earth mounds)
     3. `mossy-forest`      (Lost Woods / Korok Forest mossy boulders & gnarled roots)
     4. `faron-zonai`       (Faron Rainforest carved Zonai Mayan serpent-stone terraces + ferns)
     5. `akkala-red`        (Akkala Autumn Highlands crimson-gold turf + warm red-ochre shale)
     6. `zora-azure`        (Lanayru / Zora's Domain wet iridescent cerulean stone + water veins)
     7. `royal-bastion`     (Hyrule Castle dressed limestone bastion buttresses + blue/gold frieze)
     8. `volcanic-basalt`   (Eldin / Death Mountain polygonal basalt crags + glowing magma fissures)
     9. `gerudo-mesa`       (Gerudo Canyon Monument-Valley layered terracotta/amber sandstone mesa)
    10. `rito-canyon`       (Tabantha / Rito Village vertical fluted ochre-slate canyon spire rock)
    11. `alpine-ice`        (Hebra Mountains pillowy snow cornice + glistening pale-cyan icicles)
    12. `coastal-sea`       (Lurelin / Eventide wave-carved sea-stack cliff + foam + kelp)
    13. `sky-island`        (TotK Great Sky Island golden grass + ivory-and-gold Zonai masonry)
    14. `ancient-ruin`      (Temple of Time / Sheikah carved relief terrace + cyan glyphs + moss)
    15. `cavern-deep`       (Subterranean limestone/slate cavern strata + luminous ore)
    16. `depths-gloom`      (TotK The Depths indigo fungal-root crags + cyan spores + crimson gloom)
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[2]
sys.path.insert(0, str(WORKSPACE / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = WORKSPACE / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CLIFFS_ROOT = WORKSPACE / "tiledata" / "wild-frontier" / "cliffs"
QA_OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "7b69465e48d4761c0bbd4dbbfd826f767c34d7e9bb339dcb181b7e18d3191651/"
    "antigravity-acp/brain/2bed9b9f-101f-4ec2-b9e7-b1d1e23752d4/scratch/wf_terrain_qa"
)

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)
T = 16


def _load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255) for c in cols]
        for name, cols in raw.items()
    }


R = _load_ramps()


def rc(name: str, idx: int) -> RGBA:
    ramp = R[name]
    return ramp[max(0, min(len(ramp) - 1, idx))]


def h2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Grid:
    def __init__(self, w: int, h: int, fill: RGBA = CLEAR) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[fill for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        return self.px[max(0, min(self.h - 1, y))][max(0, min(self.w - 1, x))]

    def crop(self, x0: int, y0: int, w: int, h: int) -> Grid:
        sub = Grid(w, h, CLEAR)
        for y in range(h):
            for x in range(w):
                sub.px[y][x] = self.get(x0 + x, y0 + y)
        return sub

    def crop16(self, tx: int, ty: int) -> Grid:
        return self.crop(tx * 16, ty * 16, 16, 16)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.px for c in row])
        return im


@dataclass(frozen=True)
class CliffTheme:
    slug: str
    ko: str
    region: str
    face_mode: str
    stair_mode: str
    is_masonry: bool
    # Top surface 4-tone painterly palette (base, dark, lit, hi)
    top_base: RGBA
    top_dark: RGBA
    top_lit: RGBA
    top_hi: RGBA
    # Rim overhang / shoulder (shadow, mid, hi, cap_glint)
    brink_shadow: RGBA
    brink_mid: RGBA
    brink_hi: RGBA
    cap_glint: RGBA
    # Rock / masonry 8-tone rich cross-ramp palette (abyss -> deep -> dark -> warm_shd -> mid -> lit -> hi -> apex)
    r_abyss: RGBA
    r_deep: RGBA
    r_dark: RGBA
    r_wshd: RGBA
    r_mid: RGBA
    r_lit: RGBA
    r_hi: RGBA
    r_apex: RGBA
    # Regional accent 4-tone (dark, mid, lit, hi)
    acc_dark: RGBA
    acc_mid: RGBA
    acc_lit: RGBA
    acc_hi: RGBA
    # Stair 5-tone (dark, mid, lit, hi, rail)
    st_dark: RGBA
    st_mid: RGBA
    st_lit: RGBA
    st_hi: RGBA
    st_rail: RGBA
    seed: int


THEMES: tuple[CliffTheme, ...] = (
    # 1. Great Plateau Limestone (8 enhancement pieces only — original 24 preserved!)
    CliffTheme(
        "limestone-plateau", "석회암 고원 절벽", "시작의 대지", "strata", "stone", False,
        rc("lawn", 3), rc("lawn", 2), rc("lawn", 4), rc("lawn", 5),
        rc("lawn", 0), rc("moss", 2), rc("lawn", 5), rc("straw", 4),
        rc("stone", 0), rc("stone", 1), rc("stone", 2), rc("cream", 1),
        rc("stone", 4), rc("stone", 5), rc("cream", 4), rc("cream", 5),
        rc("moss", 1), rc("moss", 2), rc("moss", 3), rc("straw", 4),
        rc("stone", 1), rc("stone", 3), rc("stone", 5), rc("cream", 4), rc("stone", 2), 101,
    ),
    # 2. Hyrule Field / Hateno Rolling Grassy Earth Mound
    CliffTheme(
        "grassy-earth", "초원 흙언덕·둔덕", "하이랄 평원", "earth_slope", "earth_timber", False,
        rc("lawn", 3), rc("lawn", 2), rc("lawn", 4), rc("lawn", 5),
        rc("lawn", 0), rc("lawn", 1), rc("foliage", 5), rc("earth", 4),
        rc("soil", 0), rc("soil", 1), rc("soil", 2), rc("cha", 3),
        rc("earth", 2), rc("earth", 3), rc("earth", 4), rc("cedar", 5),
        rc("lawn", 1), rc("lawn", 3), rc("lawn", 4), rc("foliage", 5),
        rc("darkwood", 2), rc("wood", 4), rc("cedar", 4), rc("earth", 5), rc("wood", 2), 102,
    ),
    # 3. Korok Forest / Lost Woods Mossy Root Cliff
    CliffTheme(
        "mossy-forest", "이끼·뿌리 숲 절벽", "미혹의 숲", "moss_roots", "logs", False,
        rc("foliage", 3), rc("foliage", 2), rc("foliage", 4), rc("moss", 4),
        rc("foliage", 0), rc("foliage", 1), rc("moss", 4), rc("moss", 3),
        rc("ink", 0), rc("flagstone", 0), rc("flagstone", 1), rc("soil", 1),
        rc("flagstone", 2), rc("flagstone", 3), rc("flagstone", 4), rc("moss", 4),
        rc("wood", 2), rc("wood", 4), rc("moss", 3), rc("foliage", 5),
        rc("darkwood", 1), rc("wood", 3), rc("wood", 5), rc("cedar", 5), rc("wood", 1), 103,
    ),
    # 4. Faron Rainforest & Carved Zonai Serpent-Stone Cliff (NEW!)
    CliffTheme(
        "faron-zonai", "피로네 밀림·조나이 절벽", "피로네 우림", "faron_zonai", "stone", False,
        rc("green", 2), rc("foliage", 2), rc("green", 3), rc("foliage", 5),
        rc("green", 0), rc("foliage", 1), rc("green", 4), rc("teal", 4),
        rc("midori", 0), rc("midori", 1), rc("flagstone", 1), rc("moss", 1),
        rc("midori", 2), rc("flagstone", 3), rc("midori", 4), rc("midori", 6),
        rc("teal", 2), rc("teal", 3), rc("teal", 4), rc("teal", 5),
        rc("midori", 1), rc("flagstone", 2), rc("midori", 4), rc("midori", 5), rc("teal", 3), 113,
    ),
    # 5. Akkala Autumn Highlands Terracotta-Ochre Cliff (Painterly warm crimson/amber/olive!)
    CliffTheme(
        "akkala-red", "아칼라 단풍 적토 절벽", "아칼라 고원", "red_shale", "stone", False,
        rc("cha", 5), rc("cha", 4), rc("orange", 3), rc("orange", 4),
        rc("maple", 0), rc("maple", 2), rc("orange", 4), rc("yellow", 4),
        rc("brick", 0), rc("brick", 1), rc("brick", 2), rc("cha", 2),
        rc("aka", 3), rc("aka", 4), rc("aka", 5), rc("aka", 7),
        rc("maple", 2), rc("red", 3), rc("orange", 4), rc("yellow", 4),
        rc("brick", 1), rc("cha", 4), rc("cha", 6), rc("aka", 7), rc("brick", 2), 104,
    ),
    # 6. Lanayru / Zora's Domain Wet Iridescent Cerulean Cliff
    CliffTheme(
        "zora-azure", "라넬·조라 청옥 폭포 절벽", "조라 도메인", "zora_wet", "marble", False,
        rc("tile", 5), rc("tile", 4), rc("tile", 6), rc("coolwhite", 4),
        rc("glass", 0), rc("tile", 1), rc("glass", 5), rc("teal", 5),
        rc("tile", 0), rc("tile", 1), rc("glass", 2), rc("kawara", 2),
        rc("tile", 3), rc("glass", 4), rc("tile", 5), rc("glass", 6),
        rc("teal", 2), rc("teal", 3), rc("teal", 4), rc("glass", 6),
        rc("tile", 2), rc("tile", 4), rc("coolwhite", 3), rc("coolwhite", 5), rc("teal", 4), 105,
    ),
    # 7. Hyrule Castle Dressed Ashlar Bastion Retaining Wall
    CliffTheme(
        "royal-bastion", "하이랄 왕성 석축 옹벽", "하이랄 성", "bastion", "marble", True,
        rc("stone", 6), rc("concrete", 5), rc("concrete", 6), rc("cream", 5),
        rc("kawara", 1), rc("concrete", 2), rc("white", 5), rc("cream", 4),
        rc("kawara", 0), rc("concrete", 0), rc("concrete", 1), rc("stone", 2),
        rc("concrete", 3), rc("stone", 5), rc("concrete", 5), rc("cream", 5),
        rc("blue", 2), rc("blue", 3), rc("yellow", 3), rc("yellow", 5),
        rc("concrete", 1), rc("concrete", 4), rc("concrete", 5), rc("white", 6), rc("kawara", 3), 106,
    ),
    # 8. Eldin / Death Mountain Volcanic Basalt Crag + Magma Fissures
    CliffTheme(
        "volcanic-basalt", "올딘 화산 현무암 절벽", "데스마운틴", "basalt_hex", "iron", False,
        rc("asphalt", 2), rc("asphalt", 1), rc("asphalt", 3), rc("asphalt", 4),
        rc("kuro", 0), rc("asphalt", 0), rc("asphalt", 4), rc("red", 3),
        rc("kuro", 0), rc("asphalt", 0), rc("asphalt", 1), rc("brick", 1),
        rc("asphalt", 2), rc("asphalt", 3), rc("steel", 3), rc("steel", 4),
        rc("red", 2), rc("red", 4), rc("orange", 4), rc("yellow", 4),
        rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 5), rc("orange", 3), 107,
    ),
    # 9. Gerudo Canyon Monument-Valley Layered Sandstone Mesa
    CliffTheme(
        "gerudo-mesa", "겔드 대협곡 붉은 사암 메사", "겔드 사막", "mesa_bands", "sandstone", False,
        rc("cha", 7), rc("cedar", 5), rc("cedar", 6), rc("rooftile", 6),
        rc("cha", 1), rc("cha", 2), rc("cedar", 6), rc("aka", 7),
        rc("cha", 0), rc("cha", 1), rc("brick", 2), rc("cha", 3),
        rc("aka", 4), rc("brick", 5), rc("aka", 6), rc("aka", 7),
        rc("rooftile", 3), rc("rooftile", 4), rc("orange", 4), rc("yellow", 4),
        rc("cha", 2), rc("cha", 5), rc("cedar", 5), rc("cream", 4), rc("teal", 3), 108,
    ),
    # 10. Tabantha / Rito Village Vertical Fluted Canyon Spire Cliff (NEW!)
    CliffTheme(
        "rito-canyon", "타반타·리토 협곡 기둥암벽", "타반타·리토", "rito_spires", "snow_wood", False,
        rc("stone", 5), rc("stone", 4), rc("concrete", 5), rc("coolwhite", 4),
        rc("stone", 1), rc("stone", 2), rc("coolwhite", 4), rc("earth", 4),
        rc("stone", 0), rc("stone", 1), rc("earth", 1), rc("stone", 2),
        rc("stone", 3), rc("earth", 3), rc("stone", 5), rc("cream", 4),
        rc("coolwhite", 3), rc("coolwhite", 4), rc("coolwhite", 5), rc("white", 6),
        rc("wood", 2), rc("wood", 4), rc("cedar", 4), rc("cedar", 6), rc("wood", 3), 114,
    ),
    # 11. Hebra Peaks Pillowy Snow Cornice & Icicle Cliff
    CliffTheme(
        "alpine-ice", "헤브라 설산 고산 빙벽", "헤브라 설산", "ice_cornice", "snow_wood", False,
        rc("coolwhite", 4), rc("coolwhite", 3), rc("coolwhite", 5), rc("white", 6),
        rc("tile", 2), rc("coolwhite", 2), rc("white", 6), rc("glass", 6),
        rc("tile", 0), rc("tile", 1), rc("tile", 2), rc("kawara", 3),
        rc("tile", 3), rc("kawara", 5), rc("tile", 6), rc("glass", 6),
        rc("glass", 4), rc("glass", 5), rc("glass", 6), rc("white", 6),
        rc("wood", 2), rc("wood", 4), rc("coolwhite", 4), rc("white", 6), rc("cedar", 3), 109,
    ),
    # 12. Lurelin / Eventide Tropical Coastal Sea-Stack Cliff
    CliffTheme(
        "coastal-sea", "우오토리 남국 해식 암벽", "우오토리 해안", "sea_stack", "coastal_plank", False,
        rc("straw", 4), rc("straw", 3), rc("straw", 5), rc("cream", 5),
        rc("lawn", 1), rc("ibushi", 2), rc("lawn", 4), rc("straw", 5),
        rc("kuro", 0), rc("kuro", 1), rc("ibushi", 2), rc("stone", 2),
        rc("ibushi", 3), rc("ibushi", 4), rc("ibushi", 5), rc("stone", 6),
        rc("teal", 1), rc("teal", 2), rc("teal", 4), rc("white", 6),
        rc("wood", 2), rc("cedar", 3), rc("cedar", 5), rc("straw", 5), rc("wood", 3), 110,
    ),
    # 13. TotK Great Sky Island Golden Grass & Ivory-Gold Zonai Masonry Cliff (NEW!)
    CliffTheme(
        "sky-island", "하늘섬 황금초원·백금 석벽", "시작의 하늘섬", "sky_island", "marble", False,
        rc("yellow", 3), rc("orange", 3), rc("yellow", 4), rc("yellow", 5),
        rc("orange", 1), rc("orange", 2), rc("yellow", 5), rc("cream", 5),
        rc("stone", 1), rc("stone", 2), rc("cream", 1), rc("kinari", 2),
        rc("stone", 5), rc("cream", 4), rc("concrete", 6), rc("white", 6),
        rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5),
        rc("cream", 2), rc("cream", 4), rc("cream", 5), rc("white", 6), rc("yellow", 3), 115,
    ),
    # 14. Temple of Time / Sheikah Carved Relief Stone Terrace
    CliffTheme(
        "ancient-ruin", "시간의 신전·고대 석조 단차", "시간의 신전", "ruin_relief", "stone", True,
        rc("flagstone", 4), rc("flagstone", 3), rc("flagstone", 5), rc("cream", 4),
        rc("flagstone", 0), rc("moss", 2), rc("flagstone", 5), rc("cream", 4),
        rc("flagstone", 0), rc("flagstone", 1), rc("flagstone", 2), rc("stone", 2),
        rc("flagstone", 3), rc("flagstone", 4), rc("flagstone", 5), rc("cream", 4),
        rc("moss", 1), rc("moss", 2), rc("moss", 3), rc("glass", 5),
        rc("flagstone", 1), rc("flagstone", 3), rc("flagstone", 4), rc("cream", 4), rc("moss", 2), 111,
    ),
    # 15. Subterranean Limestone/Slate Cavern Cliff
    CliffTheme(
        "cavern-deep", "지하 동굴 심층 암벽", "지하 동굴", "cavern_crag", "stone", False,
        rc("pavement", 2), rc("pavement", 1), rc("pavement", 3), rc("pavement", 4),
        rc("kuro", 0), rc("pavement", 0), rc("pavement", 4), rc("stone", 4),
        rc("kuro", 0), rc("pavement", 0), rc("pavement", 1), rc("concrete", 1),
        rc("pavement", 2), rc("pavement", 3), rc("pavement", 4), rc("stone", 5),
        rc("glass", 2), rc("glass", 4), rc("glass", 5), rc("glass", 6),
        rc("pavement", 0), rc("pavement", 2), rc("pavement", 4), rc("pavement", 5), rc("kuro", 2), 112,
    ),
    # 16. TotK The Depths Indigo Fungal-Root & Gloom Chasm Cliff (NEW!)
    CliffTheme(
        "depths-gloom", "지저 심연 포자·독기 암벽", "지저(심연)", "depths_gloom", "iron", False,
        rc("navy", 1), rc("navy", 0), rc("navy", 2), rc("navy", 3),
        rc("ink", 0), rc("navy", 0), rc("teal", 3), rc("pink", 3),
        rc("ink", 0), rc("navy", 0), rc("ink", 1), rc("navy", 1),
        rc("kawara", 1), rc("navy", 2), rc("kawara", 3), rc("navy", 4),
        rc("pink", 2), rc("red", 3), rc("teal", 4), rc("glass", 6),
        rc("ink", 1), rc("kawara", 1), rc("kawara", 3), rc("kawara", 4), rc("pink", 2), 116,
    ),
)

assert len(THEMES) == 16


# ---------------------------------------------------------------------------
# Painterly Calm Top Surface (matches Wave 1-5 horizontal brushstroke feel)
# ---------------------------------------------------------------------------

def paint_top_surface(g: Grid, th: CliffTheme) -> None:
    for y in range(g.h):
        for x in range(g.w):
            g.set(x, y, th.top_base)
    dark_c = ((2, 3, 2), (10, 5, 2), (6, 9, 2), (13, 11, 2), (3, 14, 2))
    lite_c = ((3, 2, 2), (11, 4, 2), (7, 8, 2), (1, 12, 2), (9, 13, 2))
    for ty in range(0, g.h, 16):
        for tx in range(0, g.w, 16):
            for cx, cy, cw in dark_c:
                for dx in range(cw):
                    g.set(tx + ((cx + dx) % 16), ty + cy, th.top_dark)
            for cx, cy, cw in lite_c:
                for dx in range(cw):
                    g.set(tx + ((cx + dx) % 16), ty + cy, th.top_lit)
            if th.is_masonry:
                for x in range(16):
                    if x in (4, 12):
                        g.set(tx + x, ty + 4, th.top_dark)
                        g.set(tx + x, ty + 12, th.top_dark)
            elif th.face_mode == "red_shale":
                g.set(tx + 5, ty + 6, th.acc_mid)
                g.set(tx + 6, ty + 6, th.acc_lit)
                g.set(tx + 11, ty + 11, th.acc_hi)
            elif th.face_mode == "sky_island":
                g.set(tx + 4, ty + 5, th.top_hi)
                g.set(tx + 5, ty + 5, th.top_lit)
                g.set(tx + 12, ty + 10, th.top_hi)
            elif th.face_mode == "depths_gloom":
                g.set(tx + 6, ty + 7, th.acc_lit)
                g.set(tx + 12, ty + 4, th.acc_mid)


# ---------------------------------------------------------------------------
# 1. Sculpted Organic Overhang Rims (8 outer + 4 concave inner L-corners)
#    Modeled after `pilot_gen_b2_cliffs.py` — ZERO rigid 1px wireframe boxes!
# ---------------------------------------------------------------------------

PROF_N = (1, 1, 0, 0, 0, 1, 2, 1, 1, 0, 0, 1, 2, 1, 0, 1)
PROF_W = (1, 1, 0, 0, 1, 2, 1, 0, 0, 1, 2, 1, 1, 0, 1, 1)
PROF_E = (1, 0, 0, 1, 1, 2, 1, 0, 1, 2, 1, 0, 0, 1, 1, 1)
BRINK_S = (45, 45, 46, 46, 45, 44, 44, 45, 46, 46, 45, 44, 45, 46, 46, 45)


def build_rims_and_inners(th: CliffTheme) -> dict[str, Grid]:
    g = Grid(48, 48, th.top_base)
    paint_top_surface(g, th)
    ism = th.is_masonry
    is_snow = th.face_mode == "ice_cornice"

    # Outer shoulders N, W, E with organic scalloped grass/snow/rock overhang
    for y in range(48):
        wy = 0 if ism else (PROF_W[y % 16] if y < 42 else 1)
        ey = 0 if ism else (PROF_E[y % 16] if y < 42 else 1)
        for x in range(48):
            nx = 0 if ism else PROF_N[x % 16]
            dn = y - nx
            dw = x - wy
            de = (47 - ey) - x
            c_nw = (dn + dw) - 3 if (x < 9 and y < 9 and not ism) else 999
            c_ne = (dn + de) - 3 if (x > 38 and y < 9 and not ism) else 999
            d = min(dn, dw, de, c_nw, c_ne)

            if d < 0:
                # Self-contained outer shadow bevel (matches rock depth without green halo!)
                g.set(x, y, th.r_deep if d == -1 else th.r_dark)
            elif d == 0:
                g.set(x, y, th.r_abyss if (de <= min(dn, dw)) else th.brink_shadow)
            elif d == 1:
                if ism:
                    j = (x + y) % 8 == 0
                    g.set(x, y, th.r_dark if j else (th.r_apex if dn <= min(dw, de) else th.r_hi))
                elif is_snow:
                    g.set(x, y, th.top_hi if (x + y) % 3 != 0 else th.acc_lit)
                else:
                    if de <= min(dn, dw):
                        g.set(x, y, th.r_wshd if y % 5 in (2, 3) else th.brink_mid)
                    elif dn <= dw:
                        g.set(x, y, th.cap_glint if x % 7 in (2, 3) else th.brink_hi)
                    else:
                        g.set(x, y, th.cap_glint if y % 7 in (2, 3) else th.brink_hi)
            elif d == 2:
                if ism:
                    g.set(x, y, th.r_dark if (de <= min(dn, dw)) else th.r_lit)
                elif de <= min(dn, dw):
                    if y % 3 != 0:
                        g.set(x, y, th.brink_mid if y % 2 == 0 else th.top_dark)
                else:
                    if (x + y) % 3 != 0:
                        g.set(x, y, th.top_lit if (x + y) % 2 == 0 else th.brink_hi)
            elif d == 3 and not ism:
                if dn <= min(dw, de) and x % 4 == 1:
                    g.set(x, y, th.top_hi)

    # Organic scalloped South Cliff Brink (`y = 44..47`)
    for x in range(2, 46):
        xm = x % 16
        if ism:
            j = (x % 8 == 0)
            g.set(x, 44, th.r_mid if not j else th.r_dark)
            g.set(x, 45, th.r_apex if not j else th.r_mid)
            g.set(x, 46, th.r_hi if not j else th.r_dark)
            g.set(x, 47, th.r_deep if j else th.r_mid)
        elif is_snow:
            by = BRINK_S[xm]
            g.set(x, by, th.top_hi)
            for yy in range(by + 1, 47):
                g.set(x, yy, th.top_lit if (x + yy) % 3 != 0 else th.acc_lit)
            g.set(x, 47, th.acc_mid if xm % 4 == 0 else th.top_dark)
        else:
            by = BRINK_S[xm]
            g.set(x, by, th.brink_hi if xm in (1, 2, 5, 6, 10, 11, 14) else th.top_lit)
            for yy in range(by + 1, 47):
                g.set(x, yy, th.top_lit if (by == 44 and yy == 45) else (th.top_base if xm % 2 == 0 else th.top_dark))
            g.set(x, 47, th.cap_glint if xm in (3, 9) else th.brink_mid)

    # Rounded SW / SE corner shoulders feeding both face_top_l/r and diag_sw/se!
    for y in range(42, 48):
        g.set(0, y, th.r_deep if y < 45 else th.r_abyss)
        g.set(1, y, th.brink_shadow if y >= 44 else th.r_deep)
        g.set(2, y, th.cap_glint if y in (45, 47) else th.brink_hi)
        g.set(3, y, th.top_lit if y >= 45 else th.top_base)
        g.set(47, y, th.r_deep if y < 45 else th.r_abyss)
        g.set(46, y, th.r_abyss if y >= 45 else th.r_deep)
        g.set(45, y, th.r_wshd if y in (45, 47) else th.brink_mid)
        g.set(44, y, th.top_dark if y >= 45 else th.top_base)

    out: dict[str, Grid] = {
        "rim_nw": g.crop16(0, 0),
        "rim_n": g.crop16(1, 0),
        "rim_ne": g.crop16(2, 0),
        "rim_w": g.crop16(0, 1),
        "rim_e": g.crop16(2, 1),
        "rim_sw": g.crop16(0, 2),
        "rim_s": g.crop16(1, 2),
        "rim_se": g.crop16(2, 2),
    }

    # 4 Concave Inner L-Corners (soft sculpted corner curve)
    for corner in ("nw", "ne", "sw", "se"):
        ig = Grid(16, 16, th.top_base)
        paint_top_surface(ig, th)
        for y in range(16):
            for x in range(16):
                dx = x if "w" in corner else (15 - x)
                dy = y if "n" in corner else (15 - y)
                dist = math.hypot(dx, dy)
                if dist < 2.0:
                    ig.set(x, y, th.r_abyss)
                elif dist < 3.1:
                    ig.set(x, y, th.brink_shadow if "n" in corner else th.r_deep)
                elif dist < 4.4:
                    ig.set(x, y, th.r_hi if ism else th.brink_hi)
                elif dist < 5.6:
                    ig.set(x, y, th.top_lit if "w" in corner else th.brink_mid)
        out[f"inner_{corner}"] = ig

    return out


# ---------------------------------------------------------------------------
# 2. True 3D Sculpted Multi-Course Faceted Cliff Wall (48x32)
#    Every block gets top-left sunlight, warm/cool facets & regional craft!
# ---------------------------------------------------------------------------

BED_Y1 = (10, 10, 10, 11, 11, 11, 10, 9, 9, 9, 10, 10, 10, 11, 11, 10)
BED_Y2 = (19, 19, 18, 18, 18, 19, 20, 20, 20, 19, 18, 18, 19, 19, 20, 19)
BED_Y3 = (25, 26, 26, 26, 25, 25, 25, 26, 26, 25, 25, 25, 26, 26, 25, 25)
GRASS_DROP = (3, 3, 2, 2, 3, 4, 4, 3, 2, 2, 3, 4, 3, 2, 2, 3)


def _sculpted_strata_block(x: int, y: int, th: CliffTheme) -> tuple[RGBA, int, int, int, bool]:
    """Core `pilot_gen_b2_cliffs.py` 4-course 3D faceted sedimentary block shader.
    Returns (color, course, bx, bw, is_vjoint).
    """
    xm = x % 16
    b1, b2, b3 = BED_Y1[xm], BED_Y2[xm], BED_Y3[xm]
    if y <= b1:
        course = 0
        if xm in (6, 13):
            is_vj, bx, bw = True, 0, 1
        elif 7 <= xm <= 12:
            is_vj, bx, bw = False, xm - 7, 6
        else:
            is_vj, bx, bw = False, (xm - 14) % 16, 8
        by_top, by_bot = 3, b1
    elif y <= b2:
        course = 1
        if xm in (2, 10):
            is_vj, bx, bw = True, 0, 1
        elif 3 <= xm <= 9:
            is_vj, bx, bw = False, xm - 3, 7
        else:
            is_vj, bx, bw = False, (xm - 11) % 16, 7
        by_top, by_bot = b1 + 1, b2
    elif y <= b3:
        course = 2
        if xm in (5, 14):
            is_vj, bx, bw = True, 0, 1
        elif 6 <= xm <= 13:
            is_vj, bx, bw = False, xm - 6, 8
        else:
            is_vj, bx, bw = False, (xm - 15) % 16, 6
        by_top, by_bot = b2 + 1, b3
    else:
        course = 3
        if xm in (1, 9):
            is_vj, bx, bw = True, 0, 1
        elif 2 <= xm <= 8:
            is_vj, bx, bw = False, xm - 2, 7
        else:
            is_vj, bx, bw = False, (xm - 10) % 16, 7
        by_top, by_bot = b3 + 1, 30

    rn = h2(x, y, th.seed)
    if y == 31:
        return th.r_abyss, course, bx, bw, is_vj
    if is_vj:
        c = th.r_abyss if (y == by_top or y == by_bot) else th.r_deep
        return c, course, bx, bw, is_vj
    if y == by_bot:
        # Deep horizontal bedding undercut shadow
        return (th.r_abyss if course in (0, 1, 3) else th.r_deep), course, bx, bw, is_vj
    if y == by_top:
        # Crisp sunlit top shelf catchlight on each projecting rock stratum!
        if bx <= 2:
            c = th.r_apex if course <= 1 else th.r_hi
        elif bx >= bw - 1:
            c = th.r_mid if course <= 1 else th.r_dark
        else:
            c = th.r_hi if course <= 1 else th.r_lit
        return c, course, bx, bw, is_vj

    # True 3/4 faceted left-to-right shading across each individual rock slab
    if bx == 0:
        c = th.r_apex if (course == 0 and y == by_top + 1) else (th.r_hi if course <= 1 else th.r_lit)
    elif bx == 1:
        c = th.r_hi if course == 0 else (th.r_lit if course <= 2 else th.r_mid)
    elif bx >= bw - 1:
        c = th.r_dark if course <= 1 else th.r_deep
    elif bx == bw - 2:
        c = th.r_wshd if (course >= 1 and rn % 3 != 0) else th.r_mid
    else:
        if course == 0:
            c = th.r_hi if rn % 4 == 0 else th.r_lit
        elif course == 1:
            c = th.r_lit if rn % 3 != 0 else th.r_mid
        elif course == 2:
            c = th.r_mid if rn % 3 != 0 else th.r_wshd
        else:
            c = th.r_wshd if rn % 3 == 0 else th.r_dark
    return c, course, bx, bw, is_vj


def build_cliff_wall(th: CliffTheme) -> tuple[Grid, dict[str, Grid]]:
    wall = Grid(48, 32, th.r_mid)
    mode = th.face_mode
    s = th.seed

    for y in range(32):
        for x in range(48):
            xm = x % 16
            rn = h2(x, y, s)
            base_c, course, bx, bw, is_vj = _sculpted_strata_block(x, y, th)

            if mode == "earth_slope":
                # Lush overhanging meadow grass scallops + sculpted loamy earthen terraces + embedded fieldstones!
                gd = GRASS_DROP[xm] + 2
                if y < gd:
                    if y == 0:
                        c = th.acc_hi if xm % 3 != 0 else th.acc_lit
                    elif y == gd - 1:
                        c = th.brink_shadow if xm % 2 == 0 else th.acc_dark
                    elif y == gd - 2:
                        c = th.acc_mid if xm % 3 != 0 else th.acc_lit
                    else:
                        c = th.acc_lit if (x + y) % 3 != 0 else th.acc_mid
                elif y == gd:
                    c = th.r_abyss
                elif y == gd + 1:
                    c = th.r_apex if xm % 4 in (1, 2) else th.r_hi
                else:
                    c = base_c
                    # Embedded rounded pale fieldstones inside the earthen bank!
                    if (xm in (4, 5) and y in (13, 14)) or (xm in (11, 12) and y in (21, 22)):
                        c = rc("stone", 5) if y in (13, 21) else rc("stone", 2)
                    elif (xm in (8, 9) and y == 17) or (xm in (2, 3) and y == 25):
                        c = th.acc_lit  # little clover/grass tuft growing from soil ledge!

            elif mode == "moss_roots":
                # Sculpted forest mossy boulders + gnarled brown tree roots + hanging moss curtains
                gd = GRASS_DROP[xm] + 1
                root_l = (xm == 3 and 3 <= y <= 29) or (xm == 4 and 8 <= y <= 29)
                root_r = (xm == 12 and 5 <= y <= 28) or (xm == 13 and 12 <= y <= 28)
                if y < gd:
                    c = th.acc_hi if y <= 1 else (th.acc_lit if y < gd - 1 else th.brink_shadow)
                elif y == gd:
                    c = th.r_abyss
                elif root_l or root_r:
                    # Sculpted 3D gnarled brown tree root hugging boulders
                    is_left_lit = (xm in (3, 12))
                    if y % 7 == 0:
                        c = th.r_abyss
                    else:
                        c = th.acc_mid if is_left_lit else th.acc_dark
                else:
                    c = base_c
                    # Hanging moss cushion drapes along upper boulder seams
                    mlen = 6 + (h2(xm, 5, s) % 6)
                    if gd < y < mlen and xm % 4 in (0, 1):
                        c = th.acc_hi if y == mlen - 1 else th.acc_lit
                    elif y == BED_Y1[xm] + 1 and xm % 3 == 1:
                        c = th.acc_lit

            elif mode == "faron_zonai":
                # Faron Rainforest carved Zonai/Mayan serpent-stone terraced blocks + emerald fern drapes + jade glyphs!
                gd = GRASS_DROP[xm] + 1
                if y < gd:
                    c = th.top_hi if y == 0 else (th.top_lit if y < gd - 1 else th.brink_shadow)
                elif y == gd:
                    c = th.r_abyss
                elif 7 <= y <= 15 and not is_vj:
                    # Carved Zonai geometric serpent-spiral frieze course!
                    frame = y in (7, 15) or xm in (0, 15)
                    spiral = (
                        (y == 9 and xm in (3, 4, 5, 10, 11, 12))
                        or (y == 13 and xm in (3, 4, 5, 10, 11, 12))
                        or (y == 11 and xm in (4, 5, 7, 8, 10, 11))
                        or (xm in (3, 12) and y in (10, 11, 12))
                    )
                    if frame:
                        c = th.r_abyss if y == 7 else th.r_hi
                    elif spiral:
                        c = th.acc_hi if (y == 11 and xm in (7, 8)) else (th.acc_lit if y <= 11 else th.r_abyss)
                    else:
                        c = base_c
                else:
                    c = base_c
                    # Hanging tropical fern tendrils on left/right joints
                    if (xm in (1, 2) and y in (5, 6, 7, 8, 16, 17, 18)) or (xm in (13, 14) and y in (5, 6, 7, 20, 21, 22)):
                        c = th.top_hi if y % 2 == 0 else th.top_lit

            elif mode == "red_shale":
                # Akkala painterly crimson/amber autumn grass overhang over sculpted warm terracotta-ochre shale blocks
                gd = GRASS_DROP[xm] + 1
                if y < gd:
                    if y == 0:
                        c = th.acc_hi if xm % 4 == 1 else th.acc_lit
                    elif y == gd - 1:
                        c = th.brink_shadow
                    else:
                        c = th.acc_mid if xm % 3 == 0 else th.top_base
                elif y == gd:
                    c = th.r_abyss
                else:
                    c = base_c
                    # Perched autumn maple leaf pockets on cliff shelves
                    if (y == BED_Y1[xm] - 1 and xm in (3, 4, 10, 11)) or (y == BED_Y2[xm] - 1 and xm in (7, 8)):
                        c = th.acc_hi if xm % 2 == 0 else th.acc_mid

            elif mode == "zora_wet":
                # Wet iridescent cerulean-teal sculpted Zora canyon rock + diagonal gleaming silver-aqua water veins!
                if y == 0:
                    c = th.r_apex if xm % 3 != 0 else th.acc_hi
                elif y == 1:
                    c = th.r_hi
                elif y == 2:
                    c = th.r_abyss
                else:
                    c = base_c
                    # Iridescent diagonal aqua/turquoise water veins & wet specular catchlights
                    v1 = ((xm + y // 2) % 16) in (4, 5)
                    v2 = ((xm - y // 3) % 16) == 12
                    if v1 and 4 <= y <= 29 and y not in (BED_Y1[xm], BED_Y2[xm]):
                        c = th.acc_hi if y % 4 == 0 else th.acc_lit
                    elif v2 and 6 <= y <= 28:
                        c = th.acc_mid
                    elif y == BED_Y1[xm] + 1 or y == BED_Y2[xm] + 1:
                        c = th.acc_hi if xm % 4 < 2 else th.r_apex

            elif mode == "bastion":
                # Hyrule Castle dressed limestone bastion masonry + projecting buttresses + royal blue/gold frieze!
                buttress = xm in (0, 1, 15)
                if y == 0:
                    c = th.r_apex
                elif y == 1:
                    c = th.r_hi
                elif y == 2:
                    c = th.r_deep
                elif y == 3:
                    c = th.acc_hi if (xm % 4 == 2) else th.acc_mid
                elif y == 4:
                    c = th.acc_dark if (xm % 4 != 2) else th.acc_lit
                elif y == 31:
                    c = th.r_abyss
                elif buttress and y >= 5:
                    if xm == 15:
                        c = th.r_apex if y % 6 == 1 else (th.r_hi if y % 6 != 0 else th.r_dark)
                    elif xm == 0:
                        c = th.r_lit if y % 6 != 0 else th.r_deep
                    else:
                        c = th.r_dark
                else:
                    course_b = (y - 5) // 6
                    ly = (y - 5) % 6
                    vseam = ((xm + (4 if course_b % 2 else 0)) % 8) == 0
                    if ly == 0 or vseam:
                        c = th.r_deep if ly == 0 else th.r_dark
                    elif ly == 1:
                        c = th.r_apex if y < 16 else th.r_hi
                    elif y >= 27:
                        c = th.r_hi if y == 27 else (th.r_mid if y < 30 else th.r_dark)
                    else:
                        c = th.r_lit if (course_b < 2 and rn % 3 != 0) else th.r_mid

            elif mode == "basalt_hex":
                # Eldin / Death Mountain sculpted polygonal hexagonal basalt columns + glowing molten lava cracks!
                col_i = xm // 5
                lx = xm % 5
                step_y = (y + col_i * 4) % 10
                if y <= 2:
                    c = th.r_hi if y == 0 else (th.r_lit if y == 1 else th.r_abyss)
                elif y == 31:
                    c = th.r_abyss
                elif lx == 0:
                    # Deep basalt joint — pulsing molten magma fissures in lower crags!
                    if (col_i == 1 and 13 <= y <= 27) or (col_i == 2 and 18 <= y <= 28):
                        c = th.acc_hi if y % 4 == 0 else (th.acc_lit if y % 2 == 0 else th.acc_mid)
                    else:
                        c = th.r_abyss
                elif step_y == 0 and y >= 5:
                    c = th.acc_mid if (y > 16 and col_i == 1 and lx in (1, 2)) else th.r_abyss
                elif step_y == 1 and y >= 6:
                    c = th.r_apex if lx == 1 else th.r_hi
                elif lx == 1:
                    c = th.r_hi if y < 14 else th.r_lit
                elif lx == 2:
                    c = th.r_lit if y < 16 else th.r_mid
                elif lx == 3:
                    c = th.r_mid if y < 20 else th.r_wshd
                else:
                    c = th.r_dark if y < 22 else th.r_deep

            elif mode == "mesa_bands":
                # Gerudo Canyon Monument-Valley sculpted multi-band sedimentary sandstone mesa!
                if y <= 2:
                    c = th.top_hi if y == 0 else (th.r_apex if y == 1 else th.r_abyss)
                else:
                    # Blend sculpted 3D block shading with dramatic warm horizontal terracotta/amber/ochre canyon bands!
                    band = (y + (1 if xm in (4, 5, 11, 12) else 0))
                    if band in (6, 13, 20, 26):
                        c = th.r_deep
                    elif band in (7, 14, 21, 27):
                        c = th.r_apex if bx <= 2 else (th.acc_hi if bx < bw - 1 else th.r_lit)
                    elif band in (10, 11, 23, 24):
                        c = th.acc_mid if bx < bw - 1 else th.r_dark
                    else:
                        c = base_c

            elif mode == "rito_spires":
                # Tabantha / Rito Village dramatic vertical fluted ochre-slate canyon spire ribs + snow-dusted ledges!
                if y <= 2:
                    c = th.acc_hi if (xm % 4 in (0, 1) and y == 0) else (th.r_apex if y == 0 else (th.r_hi if y == 1 else th.r_abyss))
                elif y == 31:
                    c = th.r_abyss
                else:
                    # Vertical canyon spire ribs (4px fluted columns) with occasional snow-dusted horizontal shelves
                    rib_x = xm % 4
                    shelf = (y == 12 and xm in (2, 3, 4, 5, 10, 11, 12)) or (y == 22 and xm in (6, 7, 8, 9))
                    if shelf:
                        c = th.acc_hi if y == 12 else th.acc_lit
                    elif rib_x == 0:
                        c = th.r_abyss if y % 5 != 0 else th.r_deep
                    elif rib_x == 1:
                        c = th.r_apex if y < 12 else (th.r_hi if y < 22 else th.r_lit)
                    elif rib_x == 2:
                        c = th.r_lit if y < 16 else th.r_mid
                    else:
                        c = th.r_wshd if y < 20 else th.r_dark

            elif mode == "ice_cornice":
                # Hebra Peaks pillowy white snow cornice overhang + glistening cyan icicles over frosted blue crags!
                icicle_len = (5, 7, 11, 8, 5, 4, 6, 10, 12, 8, 5, 4, 7, 9, 6, 5)[xm]
                if y < 4:
                    c = th.top_hi if y <= 1 else (th.top_lit if y == 2 else th.top_base)
                elif y < icicle_len:
                    if y == icicle_len - 1:
                        c = th.acc_hi
                    elif y == icicle_len - 2:
                        c = th.acc_lit
                    else:
                        c = th.top_lit if (xm % 2 == 0) else th.acc_mid
                elif y == icicle_len:
                    c = th.r_abyss
                else:
                    c = base_c
                    if y in (BED_Y2[xm] + 1, BED_Y3[xm] + 1) and xm % 3 != 0:
                        c = th.acc_lit

            elif mode == "sea_stack":
                # Tropical coastal grassy-sand brow over wave-carved dark sea-stack boulders + kelp & seafoam base!
                gd = GRASS_DROP[xm] + 1
                if y < gd:
                    c = rc("lawn", 4) if y == 0 else (rc("lawn", 3) if y < gd - 1 else rc("lawn", 1))
                elif y == gd:
                    c = th.r_abyss
                elif y == 30:
                    c = th.acc_hi if xm % 4 in (1, 2) else th.r_deep  # glistening seafoam collar
                elif y == 31:
                    c = th.r_abyss
                else:
                    c = base_c
                    # Wet dark wave-cut notch + dripping teal kelp in lower half
                    if y >= 21 and ((xm in (2, 3, 9, 10) and y <= 29) or (xm == 14 and y <= 28)):
                        c = th.acc_lit if y < 24 else (th.acc_mid if y % 2 == 0 else th.acc_dark)

            elif mode == "sky_island":
                # TotK Great Sky Island golden-amber sunlit grass overhang over carved ivory-and-gold Zonai temple masonry!
                gd = GRASS_DROP[xm] + 1
                if y < gd:
                    c = th.top_hi if y == 0 else (th.top_lit if y < gd - 1 else th.brink_shadow)
                elif y == gd:
                    c = th.r_abyss
                elif y == gd + 1:
                    # Gleaming gold trim band under golden sky-grass overhang!
                    c = th.acc_hi if xm % 3 != 0 else th.acc_lit
                elif y == 31:
                    c = th.r_abyss
                else:
                    # Crisp dressed ivory-white Zonai sky masonry with subtle gold geometric inlays
                    cy = (y - 6) // 6
                    ly = (y - 6) % 6
                    vj = ((xm + (4 if cy % 2 else 0)) % 8) == 0
                    if ly == 0 or vj:
                        c = th.r_dark
                    elif ly == 1:
                        c = th.r_apex
                    elif ly == 3 and (xm % 8 in (3, 4)) and cy == 1:
                        c = th.acc_hi  # gold Zonai diamond emblem!
                    else:
                        c = th.r_hi if (cy < 2 and rn % 3 != 0) else th.r_lit

            elif mode == "ruin_relief":
                # Temple of Time / Sheikah weathered relief terrace with cyan glyphs & creeping olive moss
                if y == 0:
                    c = th.r_apex
                elif y == 1:
                    c = th.r_hi
                elif y == 2:
                    c = th.r_abyss
                elif 6 <= y <= 14:
                    border = y in (6, 14) or xm in (1, 14)
                    glyph = (y == 10 and xm in (5, 6, 9, 10)) or (xm in (7, 8) and y in (8, 9, 11, 12))
                    if border:
                        c = th.r_deep if y == 6 else th.r_hi
                    elif glyph:
                        c = th.acc_hi if (y == 10 and xm in (6, 9)) else th.r_dark
                    else:
                        c = base_c
                else:
                    c = base_c
                if (xm in (2, 3) and y in (3, 4, 5, 15, 16)) or (xm in (11, 12) and y in (22, 23, 24)):
                    c = th.acc_lit if y % 2 == 0 else th.acc_mid

            elif mode == "depths_gloom":
                # TotK The Depths indigo subterranean crags + pale fungal roots + glowing cyan Poe spores + crimson Gloom!
                if y <= 2:
                    c = th.r_apex if y == 0 else (th.r_hi if y == 1 else th.r_abyss)
                else:
                    c = base_c
                    # Glowing crimson Gloom fissure running along lower joint
                    if y == BED_Y2[xm] and xm in (4, 5, 6, 7, 12, 13):
                        c = th.acc_mid if xm % 2 == 0 else th.acc_dark
                    elif (xm == 3 and y == 11) or (xm == 11 and y == 22):
                        c = th.acc_hi  # bioluminescent cyan spore node
                    elif (xm == 4 and y == 11) or (xm == 12 and y == 22):
                        c = th.acc_lit

            else:
                # cavern_crag / strata
                if y <= 2:
                    c = th.r_apex if y == 0 else (th.r_hi if y == 1 else th.r_abyss)
                else:
                    c = base_c
                    if (xm == 7 and y == 14) or (xm == 13 and y == 22):
                        c = th.acc_lit
                    elif (xm == 8 and y == 14) or (xm == 14 and y == 22):
                        c = th.acc_hi

            wall.set(x, y, c)

    # Crisp left-sunlit / right-shaded outer framing on `face_top_l/bot_l` and `face_top_r/bot_r`
    for y in range(32):
        wall.set(0, y, th.r_abyss)
        if y >= 2:
            wall.set(1, y, th.r_hi if y < 20 else th.r_lit)
        wall.set(47, y, th.r_abyss)
        if y >= 2:
            wall.set(46, y, th.r_deep if y > 16 else th.r_dark)

    pieces = {
        "face_top_l": wall.crop16(0, 0),
        "face_top_m": wall.crop16(1, 0),
        "face_top_r": wall.crop16(2, 0),
        "face_bot_l": wall.crop16(0, 1),
        "face_bot_m": wall.crop16(1, 1),
        "face_bot_r": wall.crop16(2, 1),
    }
    return wall, pieces


# ---------------------------------------------------------------------------
# 3. 45° Diagonal Outer Corners (`diag_sw_top/bot`, `diag_se_top/bot` RGBA)
# ---------------------------------------------------------------------------

def build_diagonals(th: CliffTheme, wall: Grid) -> dict[str, Grid]:
    sw = Grid(16, 32, CLEAR)
    sw_x_left = (
        2, 2, 1, 1, 1, 2, 2, 1, 1, 1, 2, 2, 2, 3, 3, 4,
        4, 5, 6, 7, 8, 8, 9, 10, 11, 12, 12, 13, 14, 14, 15, 15,
    )
    sw_drop = (0, 0, 2, 3, 4, 4, 5, 5, 5, 4, 4, 3, 3, 2, 2, 2)
    for y in range(32):
        xl = sw_x_left[y]
        for x in range(xl, 16):
            dx = x - xl
            td = sw_drop[x]
            base_c = wall.get(16 + x, y)
            if y < td:
                if dx == 0:
                    c = th.brink_shadow
                elif y == td - 1:
                    c = th.brink_mid
                else:
                    c = th.brink_hi if (x + y) % 2 == 0 else th.top_base
            elif y == td and x <= 13:
                c = th.r_abyss
            elif dx == 0:
                c = th.r_abyss
            elif dx == 1 and y >= 15:
                c = th.r_abyss if y >= 28 else th.r_deep
            elif x <= 9 and y < 22:
                bent_y = y - ((10 - x) // 2)
                if bent_y in (9, 17):
                    c = th.r_deep
                elif dx <= 2:
                    c = th.r_apex if y < 12 else th.r_hi
                elif x == 9:
                    c = th.r_hi
                else:
                    c = th.r_lit if bent_y < 14 else th.r_mid
            else:
                c = base_c
            sw.set(x, y, c)

    se = Grid(16, 32, CLEAR)
    se_x_right = (
        13, 13, 14, 14, 14, 13, 13, 14, 14, 14, 13, 13, 13, 12, 12, 11,
        11, 10, 9, 8, 7, 7, 6, 5, 4, 3, 3, 2, 1, 1, 0, 0,
    )
    se_drop = (2, 2, 2, 3, 3, 4, 4, 5, 5, 5, 4, 4, 3, 2, 0, 0)
    for y in range(32):
        xr = se_x_right[y]
        for x in range(0, xr + 1):
            dx = xr - x
            td = se_drop[x]
            base_c = wall.get(16 + x, y)
            if y < td:
                if dx == 0:
                    c = th.r_abyss
                elif y == td - 1:
                    c = th.brink_shadow
                else:
                    c = th.top_dark if (x + y) % 2 == 0 else th.brink_mid
            elif y == td and x >= 2:
                c = th.r_abyss
            elif dx == 0:
                c = th.r_abyss
            elif dx == 1 and y >= 15:
                c = th.r_abyss if y >= 27 else th.r_deep
            elif x >= 6 and y < 22:
                bent_y = y - ((x - 5) // 2)
                if bent_y in (9, 17):
                    c = th.r_abyss
                elif x == 6:
                    c = th.r_lit if bent_y < 14 else th.r_mid
                elif dx == 1:
                    c = th.r_deep
                else:
                    c = th.r_dark if bent_y < 16 else th.r_deep
            else:
                c = base_c
            se.set(x, y, c)

    return {
        "diag_sw_top": sw.crop16(0, 0),
        "diag_sw_bot": sw.crop16(0, 1),
        "diag_se_top": se.crop16(0, 0),
        "diag_se_bot": se.crop16(0, 1),
    }


# ---------------------------------------------------------------------------
# 4. Dedicated Stairs / Ramps — Single + Left/Right Wide Stairs (6 tiles)
# ---------------------------------------------------------------------------

def build_stairs(th: CliffTheme, wall: Grid) -> dict[str, Grid]:
    out: dict[str, Grid] = {}
    for variant in ("mid", "l", "r"):
        st = Grid(16, 32, th.st_mid)
        for y in range(32):
            step_idx = y // 4
            ly = y % 4
            for x in range(16):
                if variant == "l" and x <= 2:
                    c = th.r_abyss if x == 0 else (th.st_hi if (x == 1 and ly != 3) else th.st_rail)
                    st.set(x, y, c)
                    continue
                if variant == "r" and x >= 13:
                    c = th.r_abyss if x == 15 else (th.st_dark if (x == 14 and ly != 0) else th.st_rail)
                    st.set(x, y, c)
                    continue
                if variant == "mid" and x in (0, 15):
                    st.set(x, y, th.st_dark if ly in (0, 3) else th.st_mid)
                    continue

                if th.stair_mode == "earth_timber":
                    c = th.st_hi if ly == 0 else (th.st_lit if ly == 1 else (th.r_hi if ly == 2 else th.st_dark))
                elif th.stair_mode == "logs":
                    c = (th.acc_lit if (ly == 0 and x % 4 == 0) else th.st_hi) if ly == 0 else (th.st_lit if ly == 1 else (th.st_mid if ly == 2 else th.st_dark))
                elif th.stair_mode == "marble":
                    c = th.st_hi if (ly == 0 or (ly == 1 and 4 <= x <= 11)) else (th.st_lit if ly == 1 else (th.st_mid if ly == 2 else th.st_dark))
                elif th.stair_mode == "iron":
                    c = th.st_hi if (ly == 1 and x in (3, 12)) else (th.st_lit if ly == 0 else (th.st_mid if ly == 1 else (th.r_mid if ly == 2 else th.st_dark)))
                elif th.stair_mode == "snow_wood":
                    snowy = ly in (0, 1) and ((x + step_idx * 3) % 7 in (0, 1, 2))
                    c = (th.top_hi if ly == 0 else th.top_base) if snowy else (th.st_lit if ly == 0 else (th.st_mid if ly == 1 else (th.st_rail if ly == 2 else th.st_dark)))
                else:
                    joint = ((x + step_idx * 5) % 8 == 0)
                    c = (th.st_dark if joint else th.st_hi) if ly == 0 else ((th.st_mid if joint else th.st_lit) if ly == 1 else ((th.st_dark if joint else th.st_mid) if ly == 2 else th.st_dark))
                st.set(x, y, c)

        if variant == "mid":
            out["stair_top"], out["stair_bot"] = st.crop16(0, 0), st.crop16(0, 1)
        elif variant == "l":
            out["stair_l_top"], out["stair_l_bot"] = st.crop16(0, 0), st.crop16(0, 1)
        else:
            out["stair_r_top"], out["stair_r_bot"] = st.crop16(0, 0), st.crop16(0, 1)
    return out


# ---------------------------------------------------------------------------
# 5. Biome-Themed 32x32 Cliff Cave Entrance Arch
# ---------------------------------------------------------------------------

def build_cave_arch(th: CliffTheme, wall: Grid) -> Grid:
    cave = Grid(32, 32, th.r_mid)
    for y in range(32):
        for x in range(32):
            cave.set(x, y, wall.get(16 + (x % 16), y))

    void_core = rc("kuro", 0)
    void_mid = rc("ink", 0)
    for y in range(4, 32):
        for x in range(3, 29):
            dx = x - 15.5
            if y < 18:
                dy = (18 - y) * 1.05
                r_sq = dx * dx + dy * dy
            else:
                flare = (y - 18) * 0.08
                eff_dx = max(0.0, abs(dx) - flare)
                r_sq = eff_dx * eff_dx

            if r_sq < 49.0 and y >= 10:
                if y >= 26:
                    depth = 31 - y
                    c = void_mid if depth >= 4 else ((th.r_deep if x % 3 != 0 else th.r_dark) if depth >= 2 else (th.r_lit if x % 2 == 0 else th.r_mid))
                else:
                    if dx > 4.4 and y >= 13:
                        c = th.r_dark if y % 4 != 0 else th.r_deep
                    elif r_sq > 38.0 and y < 15:
                        c = th.r_abyss
                    else:
                        c = void_mid if (y >= 23 and dx > 1.0) else void_core
                cave.set(x, y, c)
            elif 49.0 <= r_sq <= 126.0 and y <= 31:
                if r_sq > 106.0:
                    c = th.r_abyss if y < 14 else th.r_deep
                elif r_sq < 62.0:
                    c = th.r_apex if (dx < 0 and y >= 13) else th.r_abyss
                else:
                    if y < 12 and -2.5 <= dx <= 2.5:
                        c = th.r_apex if dx < 0 else th.r_hi
                    elif dx < 0:
                        c = th.r_hi if y < 20 else th.r_lit
                    else:
                        c = th.r_mid if y < 20 else th.r_dark
                    if y in (18, 24):
                        c = th.r_deep
                cave.set(x, y, c)

    if th.face_mode in ("moss_roots", "faron_zonai", "ruin_relief", "earth_slope"):
        for tx, y0, y1 in ((7, 3, 10), (9, 3, 12), (22, 3, 13), (24, 3, 9)):
            for ty in range(y0, y1 + 1):
                cave.set(tx, ty, th.top_hi if ty == y1 else th.acc_lit)
    elif th.face_mode == "ice_cornice":
        for tx, y0, y1 in ((10, 9, 13), (13, 8, 12), (18, 8, 13), (21, 9, 12)):
            for ty in range(y0, y1 + 1):
                cave.set(tx, ty, th.acc_hi if ty == y1 else th.acc_lit)
    elif th.face_mode in ("basalt_hex", "depths_gloom"):
        for tx, ty in ((9, 11), (22, 11), (8, 18), (23, 18)):
            cave.set(tx, ty, th.acc_lit)
            cave.set(tx, ty + 1, th.acc_mid)
    elif th.face_mode in ("zora_wet", "bastion", "sky_island"):
        for tx in range(13, 19):
            cave.set(tx, 6, th.acc_hi if tx in (15, 16) else th.acc_mid)
    return cave


def render_diorama_sample(out_dir: Path, th: CliffTheme) -> Image.Image:
    im = Image.new("RGBA", (8 * T, 6 * T), th.top_dark)
    top_fill = Grid(T, T, th.top_base)
    paint_top_surface(top_fill, th)
    top_im = top_fill.to_image()
    for y in range(6):
        for x in range(8):
            im.paste(top_im, (x * T, y * T))

    def paste(name: str, tx: int, ty: int) -> None:
        im.alpha_composite(Image.open(out_dir / f"{name}.png").convert("RGBA"), (tx * T, ty * T))

    paste("rim_nw", 0, 0)
    for x in range(1, 7):
        paste("rim_n", x, 0)
    paste("rim_ne", 7, 0)
    paste("rim_w", 0, 1)
    paste("inner_se", 3, 1)
    for x in (4, 5, 6):
        paste("rim_s", x, 1)
    paste("rim_se", 7, 1)
    paste("rim_sw", 0, 2)
    paste("rim_s", 1, 2)
    paste("rim_s", 2, 2)
    paste("rim_se", 3, 2)
    im.alpha_composite(Image.open(out_dir / "cave_arch.png").convert("RGBA"), (4 * T, 2 * T))
    paste("face_top_r", 6, 2)
    paste("face_bot_r", 6, 3)
    paste("diag_se_top", 7, 2)
    paste("diag_se_bot", 7, 3)
    paste("diag_sw_top", 0, 3)
    paste("diag_sw_bot", 0, 4)
    paste("stair_l_top", 1, 3)
    paste("stair_l_bot", 1, 4)
    paste("stair_r_top", 2, 3)
    paste("stair_r_bot", 2, 4)
    paste("face_top_r", 3, 3)
    paste("face_bot_r", 3, 4)
    return im


def main() -> None:
    allowed = load_palette(PALETTE_PATH)
    QA_OUT_DIR.mkdir(parents=True, exist_ok=True)
    dioramas: list[tuple[CliffTheme, Image.Image]] = []
    total = 0

    for th in THEMES:
        out_dir = CLIFFS_ROOT / th.slug
        out_dir.mkdir(parents=True, exist_ok=True)
        rims = build_rims_and_inners(th)
        wall, faces = build_cliff_wall(th)
        diags = build_diagonals(th, wall)
        stairs = build_stairs(th, wall)
        cave = build_cave_arch(th, wall)

        if th.slug == "limestone-plateau":
            to_write = {k: rims[k] for k in ("inner_nw", "inner_ne", "inner_sw", "inner_se")}
            to_write.update({k: stairs[k] for k in ("stair_l_top", "stair_l_bot", "stair_r_top", "stair_r_bot")})
        else:
            to_write = {}
            to_write.update(rims)
            to_write.update(faces)
            to_write.update(diags)
            to_write.update(stairs)
            to_write["cave_arch"] = cave

        for name, grid in to_write.items():
            p = out_dir / f"{name}.png"
            grid.to_image().save(p, optimize=True)
            rep = verify_sprite(p, allowed, forbid_pure_black=True)
            assert rep.ok, f"Verify failed for {th.slug}/{name}: {rep.errors}"
            total += 1
        dioramas.append((th, render_diorama_sample(out_dir, th)))
        print(f"[cliffs-v2] {th.slug:18s} ({th.region}) -> {len(to_write)} verified PNGs")

    scale = 3
    cw, ch = 8 * T * scale, 6 * T * scale
    pad, hdr, cols_n = 16, 22, 4
    rows_n = math.ceil(len(dioramas) / cols_n)
    sheet = Image.new("RGBA", (pad + cols_n * (cw + pad), pad + rows_n * (ch + hdr + pad)), (24, 26, 34, 255))
    draw = ImageDraw.Draw(sheet)
    for i, (th, dio) in enumerate(dioramas):
        ox = pad + (i % cols_n) * (cw + pad)
        oy = pad + (i // cols_n) * (ch + hdr + pad)
        draw.text((ox, oy), f"{i+1:02d}. {th.slug}", fill=(240, 242, 248, 255))
        sheet.paste(dio.resize((cw, ch), Image.Resampling.NEAREST), (ox, oy + hdr))
    qa = QA_OUT_DIR / "wf_cliffs_16_botw_3x.png"
    sheet.save(qa, optimize=True)
    print(f"[cliffs-v2] ALL 16 BoTW/TotK families DONE! total={total} | QA: {qa}")


if __name__ == "__main__":
    main()
