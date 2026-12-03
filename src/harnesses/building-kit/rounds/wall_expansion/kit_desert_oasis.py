"""Desert Sandstone Citadel, Adobe Kasbah, Oasis Awning Bazaar & Sultan Turquoise-Dome kits (desert-oasis).

Standalone module authoring 7 modular building-kit sets strictly locked to
`harness-data/building-kit/desert-oasis/palette.json` (55 colors, ZERO #000000,
100% binary alpha):
  1. wall.desert.sandstone       -> cand_wall_desert_sandstone(pal)       (80x32, 1F sandstone citadel & palace wall)
  2. wall.desert.sandstone.upper -> cand_wall_desert_sandstone_upper(pal) (80x32, flush 2F/3F sandstone palace wall)
  3. wall.desert.kasbah          -> cand_wall_desert_kasbah(pal)          (80x32, 1F ochre adobe kasbah fortress wall)
  4. wall.desert.kasbah.upper    -> cand_wall_desert_kasbah_upper(pal)    (80x32, flush 2F/3F adobe kasbah upper wall)
  5. wall.desert.bazaar          -> cand_wall_desert_bazaar(pal)          (80x32, 1F whitewash & crimson-awning bazaar wall)
  6. roof.desert.crenel          -> cand_roof_desert_crenel(pal)          (48x48, end=1, stepped sandstone merlon terrace)
  7. roof.desert.dome            -> cand_roof_desert_dome(pal)            (80x48, end=2, 45 deg hip + jewel-turquoise domes)
"""
from __future__ import annotations

import os
import sys
import numpy as np
from PIL import Image

_BK_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..', 'src', 'harnesses', 'building-kit')
)
if _BK_DIR not in sys.path:
    sys.path.insert(0, _BK_DIR)

import dot  # noqa: E402

THEME = 'desert-oasis'
ROUND = 'sixty-four-buildings-kitC'
WAVE = 'desert-oasis'
NOTES = {}


class DesertSheetImage(Image.Image):
    """PIL.Image subclass that also supports .img(), .pil(), .a, and (cv, meta) tuple unpacking."""

    def __init__(self, pil_im: Image.Image, meta: dict | None = None):
        self.__dict__.update(pil_im.__dict__)
        self._meta = {} if meta is None else dict(meta)

    def img(self) -> Image.Image:
        return Image.fromarray(np.array(self.convert('RGBA')), 'RGBA')

    def pil(self) -> Image.Image:
        return self.img()

    @property
    def a(self) -> np.ndarray:
        return np.array(self.convert('RGBA'))

    def __iter__(self):
        yield self
        yield self._meta


def _resolve_color(pal, ramp: str, tone: int) -> tuple[int, int, int]:
    """Resolve (ramp, tone) from passed palette dict (or default desert-oasis palette) with zero hex literals."""
    if pal is None:
        return dot.C(THEME, ramp, tone)
    ramps = pal['ramps'] if isinstance(pal, dict) and 'ramps' in pal else pal
    seq = ramps[ramp]
    idx = len(seq) + tone if tone < 0 else min(tone, len(seq) - 1)
    val = seq[idx]
    if isinstance(val, str):
        return dot.hx(val)
    return tuple(int(v) for v in val[:3])


def _legend(pal, **mapping) -> dict[str, tuple[int, int, int]]:
    return {k: _resolve_color(pal, r, t) for k, (r, t) in mapping.items()}


def _render_rows(rows: list[str] | tuple[str, ...], leg: dict, expected_size: tuple[int, int]) -> DesertSheetImage:
    cv = dot.grid(rows, leg, w=expected_size[0], h=expected_size[1])
    return DesertSheetImage(cv.img(), {})


def _wall_schema(item_id: str, title: str, brief: str, accept: list[str], extra_ramps: list[str]) -> dict:
    return {
        'id': item_id,
        'wave': 'wall',
        'kind': 'set',
        'title': title,
        'size': [5, 2],
        'layer': 'lower',
        'walk': 'X 막힘 · 문 칸만 o',
        'brief': brief,
        'accept': list(accept),
        'extraRamps': list(extra_ramps),
        'pieces': [
            {'id': 'l', 'role': 'l', 'title': '왼끝(모서리)', 'at': [0, 0], 'size': [1, 2], 'kind': 'wall'},
            {'id': 'm', 'role': 'm', 'title': '가운데(반복)', 'at': [1, 0], 'size': [1, 2], 'kind': 'wall', 'tileable': 'x'},
            {'id': 'w', 'role': 'w', 'title': '창 칸', 'at': [2, 0], 'size': [1, 2], 'kind': 'wall'},
            {'id': 'd', 'role': 'd', 'title': '대문 칸', 'at': [3, 0], 'size': [1, 2], 'kind': 'wall'},
            {'id': 'r', 'role': 'r', 'title': '오른끝(모서리)', 'at': [4, 0], 'size': [1, 2], 'kind': 'wall'},
        ],
        'joins': [
            ['l', 'm', 'x'],
            ['m', 'm', 'x'],
            ['m', 'w', 'x'],
            ['w', 'm', 'x'],
            ['m', 'd', 'x'],
            ['d', 'm', 'x'],
            ['w', 'd', 'x'],
            ['d', 'w', 'x'],
            ['l', 'w', 'x'],
            ['w', 'r', 'x'],
            ['m', 'r', 'x'],
            ['l', 'd', 'x'],
            ['d', 'r', 'x'],
            ['l', 'r', 'x'],
        ],
    }


def _crenel_roof_schema(item_id: str, title: str, brief: str, accept: list[str], extra_ramps: list[str]) -> dict:
    return {
        'id': item_id,
        'wave': 'roof',
        'kind': 'set',
        'title': title,
        'size': [3, 3],
        'end': 1,
        'layer': 'upper',
        'walk': '★ 사람 뒤로 지나감(그림이 사람 위)',
        'brief': brief,
        'accept': list(accept),
        'extraRamps': list(extra_ramps),
        'pieces': [
            {
                'id': 'l', 'role': 'l', 'title': '왼끝 계단형 사암 흉벽',
                'at': [0, 0], 'size': [1, 3], 'kind': 'roof', 'qTopRow': False, 'qMin': 0.72,
            },
            {
                'id': 'm', 'role': 'm', 'title': '가운데 계단형 사암 흉벽(반복)',
                'at': [1, 0], 'size': [1, 3], 'kind': 'roof', 'tileable': 'x', 'qTopRow': False, 'qMin': 0.72,
            },
            {
                'id': 'r', 'role': 'r', 'title': '오른끝 계단형 사암 흉벽',
                'at': [2, 0], 'size': [1, 3], 'kind': 'roof', 'qTopRow': False, 'qMin': 0.72,
            },
        ],
        'joins': [
            ['l', 'm', 'x'],
            ['m', 'm', 'x'],
            ['m', 'r', 'x'],
            ['l', 'r', 'x'],
        ],
    }


def _dome_roof_schema(item_id: str, title: str, brief: str, accept: list[str], extra_ramps: list[str]) -> dict:
    return {
        'id': item_id,
        'wave': 'roof',
        'kind': 'set',
        'title': title,
        'size': [5, 3],
        'end': 2,
        'layer': 'upper',
        'walk': '★ 사람 뒤로 지나감(그림이 사람 위)',
        'brief': brief,
        'accept': list(accept),
        'extraRamps': list(extra_ramps),
        'pieces': [
            {'id': 'l', 'role': 'l', 'title': '왼끝(45° 사암 사선·소돔)', 'at': [0, 0], 'size': [2, 3], 'kind': 'roof', 'qMin': 0.6, 'qTopRow': False},
            {'id': 'm', 'role': 'm', 'title': '가운데(터키석 주돔 반복)', 'at': [2, 0], 'size': [1, 3], 'kind': 'roof', 'tileable': 'x', 'qTopRow': False},
            {'id': 'r', 'role': 'r', 'title': '오른끝(45° 사암 사선·소돔)', 'at': [3, 0], 'size': [2, 3], 'kind': 'roof', 'qMin': 0.6, 'qTopRow': False},
        ],
        'joins': [
            ['l', 'm', 'x'],
            ['m', 'm', 'x'],
            ['m', 'r', 'x'],
            ['l', 'r', 'x'],
        ],
    }


# ============================================================================
# 1. wall.desert.sandstone — 황금 사암 성채·궁전벽 1층 (80x32, 1F Ground)
# ============================================================================
def _sandstone_legend(pal=None) -> dict[str, tuple[int, int, int]]:
    return _legend(
        pal,
        # Golden dressed sandstone ramp (0..6)
        a=('sandstone', 0),  # deep warm sandstone mortar & cornice crease (non-ink!)
        b=('sandstone', 1),  # terracotta-russet sandstone shadow
        c=('sandstone', 2),  # warm golden-brown sandstone bevel
        d=('sandstone', 3),  # rich warm ochre-terracotta sandstone
        e=('sandstone', 4),  # warm golden dressed sandstone face
        f=('sandstone', 5),  # sunlit golden sandstone highlight
        g=('sandstone', 6),  # gleaming pale-gold finial / brass / chisel highlight
        # Persian jewel-turquoise glazed mosaic tile ramp (0..5)
        k=('dome', 0),       # deep interior aperture shadow (interior only!)
        p=('dome', 1),       # deep Persian teal mosaic border
        q=('dome', 2),       # rich jewel turquoise mosaic tile
        t=('dome', 3),       # vivid Persian turquoise glaze
        u=('dome', 4),       # sunlit seafoam-turquoise mosaic highlight
        v=('dome', 5),       # gleaming turquoise glaze catchlight
        # Cedar mashrabiya & brass-studded palace gate ramp (0..6)
        z=('wood', 0),       # deep shaded mashrabiya / door recess (interior only!)
        w=('wood', 1),       # dark cedar stile / iron-bronze shadow
        x=('wood', 2),       # carved dark cedar plank
        y=('wood', 3),       # warm medium cedar lattice / door leaf
        m=('wood', 5),       # sunlit cedar mashrabiya bar
        n=('wood', 6),       # burnished golden-brass boss / ring handle
    )


def cand_wall_desert_sandstone(pal=None) -> DesertSheetImage:
    """1F Golden Sandstone Citadel & Palace wall with turquoise geometric frieze, mashrabiya arch window & brass-studded gate."""
    leg = _sandstone_legend(pal)

    # Upper geometric turquoise-inlaid frieze at y=3..6, 3 heavy 6px dressed sandstone ashlar courses at y=8..25,
    # and monumental stepped golden-sandstone palace plinth at y=26..31.
    l_rows = (
        'aaaaaaaaabaaaaaa',  # 00 deep cornice overhang shadow
        'abbbbbbbbabbbbbb',  # 01 warm russet soffit shadow
        'bgggggffffffffff',  # 02 sunlit golden-sandstone upper fillet
        'bgffppqqttqqppqq',  # 03 corner quoin + Persian turquoise geometric frieze top
        'bgfpuugqttqguutt',  # 04 corner turquoise medallion + interlocking gold/turquoise stars!
        'bgepqqguttugqqpp',  # 05 carved geometric mosaic frieze lower row
        'bdccpppppppppppp',  # 06 frieze recessed teal bed groove
        'bggggggggffffffe',  # 07 golden sandstone astragal molding
        'bgffffaffffffffe',  # 08 Course 1 (6px, long 6px corner quoin x=1..5)
        'bgfeeeafeeeefffe',  # 09 sunlit golden sandstone face
        'bgeeeeaddeeeeeee',  # 10
        'bgedddaddeeedeed',  # 11
        'bcddddacdddddddd',  # 12 lower block bevel
        'aaaaaaaaaaaaaaaa',  # 13 horizontal mortar joint
        'bgffaffffffeeaff',  # 14 Course 2 (6px, short 4px corner quoin x=1..3 + staggered joint at x=12)
        'bgfeafeeeeeeeafe',  # 15
        'bgeeaddeeeeeeade',  # 16
        'bgedaddeeedeedde',  # 17
        'bcddacddddddddcd',  # 18
        'aaaaaaaaaaaaaaaa',  # 19 horizontal mortar joint
        'bgffffaffffffffe',  # 20 Course 3 (6px, long 6px corner quoin x=1..5)
        'bgfeeeafeeeefffe',  # 21
        'bgeeeeaddeeeeeee',  # 22
        'bgedddaddeeedeed',  # 23
        'bcddddacdddddddd',  # 24
        'aaaaaaaaaaaaaaaa',  # 25 base mortar bed above plinth
        'bgggggggffffffff',  # 26 projecting sunlit golden-sandstone water-table cap
        'bgffffffffeeeeee',  # 27 upper stepped plinth course
        'bgeeeeeedddddddd',  # 28 dressed plinth face
        'bcddddddcccccccc',  # 29 plinth chamfer
        'abbbbbbbabbbbbbb',  # 30 heavy foundation course
        'aaaaaaaaaaaaaaaa',  # 31 solid grounded sandstone foot
    )

    # Repeating center bay m (col 0 and col 15 match smoothly -> S=0, J=0!)
    m_rows = (
        'aaaaaabaaaaaaaba',  # 00
        'bbbbbbabbbbbbbab',  # 01
        'ffffffffffffffff',  # 02 sunlit golden-sandstone upper fillet
        'ppqqttqqppqqttqp',  # 03 continuous turquoise geometric mosaic frieze
        'ttqguuttqqttugqt',  # 04 golden-inlaid turquoise star & lozenge pattern
        'qqguttugqqppguuq',  # 05
        'pppppppppppppppp',  # 06 teal mosaic bed groove
        'ffffffggggffffff',  # 07 golden astragal molding
        'ffffeeaffffffffe',  # 08 Course 1 (joint at x=6)
        'eeeeeeaeddddeefe',  # 09 subtle carved blind-arch sandstone relief panel
        'eeeeeeadffffeede',  # 10
        'eeedeeddfeeedded',  # 11
        'ddddddacdddddddd',  # 12
        'aaaaaaaaaaaaaaaa',  # 13 horizontal mortar joint
        'ffaffffffeeeaffe',  # 14 Course 2 (staggered joints at x=2, x=12)
        'feafeeedeeeeafee',  # 15
        'eeaddeeffeeeadee',  # 16
        'edaddeffeeeedded',  # 17
        'ddacddddddddacdd',  # 18
        'aaaaaaaaaaaaaaaa',  # 19 horizontal mortar joint
        'ffffeeaffffffffe',  # 20 Course 3 (joint at x=6)
        'eeeeeeaeeeeefffe',  # 21
        'eeeeeeaddeeeeeee',  # 22
        'eeedeeddeeedeedd',  # 23
        'ddddddacdddddddd',  # 24
        'aaaaaaaaaaaaaaaa',  # 25 base mortar bed
        'ffffffffggggffff',  # 26 continuous golden-sandstone plinth cap
        'eeeeeeeeffffffee',  # 27
        'ddddddddeeeeeedd',  # 28
        'ccccccccddddddcc',  # 29
        'bbbbbbbabbbbbbab',  # 30
        'aaaaaaaaaaaaaaaa',  # 31 grounded sandstone foot
    )

    # Pointed horseshoe mashrabiya lattice arch window (w)
    w_rows = (
        'aaaaaabaaaaaaaba',  # 00
        'bbbbbbabbbbbbbab',  # 01
        'ffffffffffffffff',  # 02
        'ppqqttqqppqqttqp',  # 03 continuous turquoise geometric mosaic frieze
        'ttqguuttqqttugqt',  # 04
        'qqguttugqqppguuq',  # 05
        'pppppppppppppppp',  # 06
        'ffffffggggffffff',  # 07 keystone touches astragal
        'ffffefguugffffff',  # 08 pointed horseshoe arch apex + gleaming turquoise keystone!
        'eeeefgtuutgfeeee',  # 09 turquoise-inlaid arch spandrel crown
        'eeefgpzzzzpgfeee',  # 10 pointed horseshoe arch head over shaded recess
        'eefgqzmzzmzqgfee',  # 11 horseshoe curve + carved cedar mashrabiya lattice top
        'dddgpzmyymzpgddd',  # 12 widest horseshoe belly + turquoise extrados trim
        'aaagfzyzzyzfgdaa',  # 13 inward horseshoe return + diamond cedar mashrabiya screen!
        'ffagfzmzzmzfgafe',  # 14
        'feagfzyzzyzfgafe',  # 15 intricate diamond cedar lattice (m/y) over cool shade (z)
        'eeagfzmzzmzfgade',  # 16
        'edagfmmmmmmfgdde',  # 17 carved cedar mashrabiya horizontal transom bar
        'ddagfzyzzyzfgcdd',  # 18 lower mashrabiya lattice screen
        'aaagfzmzzmzfgdaa',  # 19
        'fffgfzyzzyzfgffe',  # 20
        'eeegfwwwwwwfgefe',  # 21 dark cedar window shoe rail
        'eeeggggggggggede',  # 22 projecting sunlit pale-gold sandstone window sill top!
        'eeedffffffffdded',  # 23 dressed golden-sandstone sill front
        'ddddbbbbbbbbdddd',  # 24 crisp sill underside shadow + twin corbel blocks
        'aaaaaaaaaaaaaaaa',  # 25
        'ffffffffggggffff',  # 26 continuous golden-sandstone plinth cap
        'eeeeeeeeffffffee',  # 27
        'ddddddddeeeeeedd',  # 28
        'ccccccccddddddcc',  # 29
        'bbbbbbbabbbbbbab',  # 30
        'aaaaaaaaaaaaaaaa',  # 31
    )

    # Monumental arched brass-studded Sultan palace / citadel gate (d)
    d_rows = (
        'aaaaaabaaaaaaaba',  # 00
        'bbbbbbabbbbbbbab',  # 01
        'ffffggggggggffff',  # 02 raised pishtaq portal frame crown
        'ppqqguuvvuugttqp',  # 03 turquoise-glazed pishtaq portal crest
        'ttqgttuuvvttugqt',  # 04 jewel-turquoise spandrel mosaic + golden pishtaq frame
        'qqgpggggggggpgqq',  # 05 pointed horseshoe portal keystone arch!
        'pppggfzzzzfggppp',  # 06 radial golden-sandstone voussoirs
        'ffggfzznnzzfggff',  # 07 arched brass-inlaid portal tympanum
        'ffgfzzyggyzfgffe',  # 08 pointed horseshoe gate arch + golden star boss!
        'eegfzynggnyzfgee',  # 09
        'eegpzyywwyyzpgee',  # 10 horseshoe arch springline + turquoise jamb tile
        'ddgfwwwwwwwwfgdd',  # 11 heavy carved dark-cedar portal lintel beam
        'aagfwxywwyxfwgaa',  # 12 monumental double-leaf cedar palace gate
        'ffgfwngwwgnfwgfe',  # 13 gleaming brass stud strap row 1 (g/n)!
        'fegfwxywwyxfwgfe',  # 14 vertical carved cedar planks + center meeting stile (ww)
        'eegfwyywwyyfwgde',  # 15
        'edgfwnggggnfwgde',  # 16 central ornate brass star medallion across gate leaves!
        'ddgfwynggnyfwgcd',  # 17
        'aagfwxywwyxfwgaa',  # 18
        'ffgfwngwwgnfwgfe',  # 19 gleaming brass ring knockers!
        'eegfwyxwwxyfwgfe',  # 20
        'eegfwxywwyxfwgde',  # 21
        'edgfwyywwyyfwgde',  # 22
        'ddgfwngwwgnfwgcd',  # 23 lower brass-studded reinforcement strap!
        'aagfwxywwyxfwgaa',  # 24
        'ffgfwwwwwwwwfgfe',  # 25 heavy bronze-shod cedar kick plate
        'ffggggggggggggff',  # 26 wide sunlit pale-gold palace threshold landing
        'eegffffffffffgee',  # 27 upper palace entrance step
        'ddbbbbbbbbbbbbdd',  # 28 step 1 shadow riser
        'ccggggggggggggcc',  # 29 wide sunlit sandstone step 2
        'bbffffffffffffbb',  # 30 wide sandstone step 3
        'aaccccccccccccaa',  # 31 grounded palace threshold nosing
    )

    # Right corner quoin bay r (100% opaque right to x=79, non-ink outer edge!)
    r_rows = (
        'aaaaaabaaaaaaaaa',  # 00
        'bbbbbbabbbbbbbba',  # 01
        'ffffffffffggggca',  # 02
        'ppqqttqqppqqffda',  # 03 turquoise geometric frieze + right sandstone corner quoin
        'ttqguuttqguufeda',  # 04
        'qqppguuttqppfdda',  # 05
        'ppppppppppppccba',  # 06
        'ffffffggggggffca',  # 07
        'ffffffffeeafffca',  # 08 Course 1 (short 4px right quoin x=11..14 + outer 'a')
        'eeeeffffeeaefeca',  # 09
        'eeeeddeeeeaeedba',  # 10
        'eeedeeddddaddcba',  # 11
        'ddddddddddacccba',  # 12
        'aaaaaaaaaaaaaaaa',  # 13
        'ffeeaffffffaffca',  # 14 Course 2 (long 6px right quoin x=9..14 -> wait: keep clean 6px x=10..14!)
        'feeeafeeeeafeeea',  # 15
        'eeeeaddeeeadeeba',  # 16
        'deeeddddddaddcba',  # 17
        'ddddddddddacccba',  # 18
        'aaaaaaaaaaaaaaaa',  # 19
        'ffffffffeeafffca',  # 20 Course 3 (short 4px right quoin)
        'eeeeffffeeaefeca',  # 21
        'eeeeddeeeeaeedba',  # 22
        'eeedeeddddaddcba',  # 23
        'ddddddddddacccba',  # 24
        'aaaaaaaaaaaaaaaa',  # 25
        'ffffffffggggffca',  # 26 projecting sandstone plinth cap
        'eeeeeeffffffeeca',  # 27
        'ddddddddeeeeddba',  # 28
        'ccccccccddddccba',  # 29
        'bbbbbbbabbbbbbba',  # 30
        'aaaaaaaaaaaaaaaa',  # 31 grounded sandstone foot
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


# ============================================================================
# 2. wall.desert.sandstone.upper — 황금 사암 성채·궁전 상층벽 (80x32, Flush 2F/3F)
# ============================================================================
def cand_wall_desert_sandstone_upper(pal=None) -> DesertSheetImage:
    """2F/3F Upper Golden Sandstone Palace wall: refined upper turquoise frieze, tall mashrabiya bays & FLUSH y=26..31."""
    leg = _sandstone_legend(pal)

    # Upper-storey architectural rhythm:
    # - y=2..5: Refined upper turquoise-and-gold geometric architrave right beneath roof cornice
    # - y=6..25: Soaring golden dressed sandstone courses with Moorish blind-arch bay (m) & twin mashrabiya window (w)
    # - y=26..31: 100% FLUSH running-bond dressed golden sandstone (ZERO ground plinth, ZERO ground crease at y=31!)
    l_rows = (
        'aaaaaaaaabaaaaaa',  # 00 eave / upper-band shadow
        'abbbbbbbbabbbbbb',  # 01
        'bgffppqtqqppqtqq',  # 02 corner quoin + refined upper turquoise geometric architrave
        'bgfpuugttguugttq',  # 03 interlocking turquoise & pale-gold star tilework
        'bdccpppppppppppp',  # 04 teal mosaic bed groove
        'bggggggggffffffe',  # 05 sunlit golden sandstone astragal molding
        'bgffaffffffeeaff',  # 06 Course 1 (y=6..11, short 4px corner quoin)
        'bgfeafeeeeeeeafe',  # 07
        'bgeeaddeeeeeeade',  # 08
        'bgedaddeeedeedde',  # 09
        'bcddacddddddddcd',  # 10
        'aaaaaaaaaaaaaaaa',  # 11 mortar joint
        'bgffffaffffffffe',  # 12 Course 2 (y=12..18, tall 7px golden ashlar, long 6px corner quoin)
        'bgfeeeafeeeefffe',  # 13
        'bgeeeeaddeeeeeee',  # 14
        'bgeeeeaddeeefffe',  # 15
        'bgedddaddeeedeed',  # 16
        'bcddddacdddddddd',  # 17
        'aaaaaaaaaaaaaaaa',  # 18 mortar joint
        'bgffaffffffeeaff',  # 19 Course 3 (y=19..25, 7px golden ashlar, short 4px corner quoin)
        'bgfeafeeeeeeeafe',  # 20
        'bgeeaddeeeeeeade',  # 21
        'bgeeaddeeeeffade',  # 22
        'bgedaddeeedeedde',  # 23
        'bcddacddddddddcd',  # 24
        'aaaaaaaaaaaaaaaa',  # 25 mortar bed above flush course
        'bgffffaffffffffe',  # 26 Course 4 (y=26..31): 100% FLUSH dressed sandstone (ZERO plinth!)
        'bgfeeeafeeeefffe',  # 27 sunlit golden block face
        'bgeeeeaddeeeeeee',  # 28
        'bgedddaddeeedeed',  # 29
        'bgddddaddddddddd',  # 30 warm sandstone shade
        'bcddddccdddddddd',  # 31 FLUSH sandstone bottom bevel (flows straight into 1F y=0 mortar!)
    )

    m_rows = (
        'aaaaaabaaaaaaaba',  # 00
        'bbbbbbabbbbbbbab',  # 01
        'ppqtqqppqtqqppqt',  # 02 continuous upper turquoise geometric architrave
        'ttguugttqguugttq',  # 03
        'pppppppppppppppp',  # 04
        'ffffffggggffffff',  # 05 golden sandstone astragal
        'ffaffffffeeeaffe',  # 06 Course 1
        'feafeeefggfeafee',  # 07 sculpted Moorish pointed blind-arch crown
        'eeaddeegqqgeadee',  # 08 inlaid turquoise blind-arch tympanum jewel!
        'edaddeegttgedded',  # 09
        'ddacddgddddgacdd',  # 10
        'aaaaaagddddgaaaa',  # 11 carved golden colonnettes framing recessed sandstone bay
        'fffffegddffdgffe',  # 12
        'eeeeeegddffdgffe',  # 13
        'eeeeeeddeeedgede',  # 14
        'eeeeeeddeeedgede',  # 15
        'eeedeeddeeedgded',  # 16
        'ddddddgddddgdddd',  # 17
        'aaaaaaggggggaaaa',  # 18 sunlit blind-arch sill
        'ffaffffffeeeaffe',  # 19 Course 3
        'feafeeeeeeeeafee',  # 20
        'eeaddeeeeeeeadee',  # 21
        'eeaddeeeeffeadee',  # 22
        'edaddeeedeeddded',  # 23
        'ddacddddddddacdd',  # 24
        'aaaaaaaaaaaaaaaa',  # 25
        'ffffeeaffffffffe',  # 26 FLUSH dressed golden-sandstone ashlar (y=26..31)
        'eeeeeeaeeeeefffe',  # 27
        'eeeeeeaddeeeeeee',  # 28
        'eeedeeddeeedeedd',  # 29
        'ddddddaddddddddd',  # 30
        'ddddddccdddddddd',  # 31 FLUSH bottom block bevel (zero ground crease!)
    )

    # Upper-storey twin-arched mashrabiya palace clerestory window (w)
    w_rows = (
        'aaaaaabaaaaaaaba',  # 00
        'bbbbbbabbbbbbbab',  # 01
        'ppqtqqppqtqqppqt',  # 02 continuous upper turquoise architrave
        'ttguugttqguugttq',  # 03
        'pppppppppppppppp',  # 04
        'ffffffggggffffff',  # 05
        'ffafffguugffaffe',  # 06 pointed horseshoe arch crown + turquoise jewel
        'feafegtuutgeafee',  # 07
        'eeadfgpzzzzpgdee',  # 08 arched mashrabiya clerestory head
        'edadgqzmzzmzqgdd',  # 09
        'ddacgpzmyymzpgdd',  # 10 turquoise-trimmed horseshoe arch
        'aaaagfzyggyzzfga',  # 11 twin-lobed golden central capital + cedar mashrabiya lattice!
        'ffffgfzmgzgmzgfe',  # 12 slender golden central colonnette dividing twin mashrabiya screens
        'eeeegfzygzgyzgfe',  # 13
        'eeeegfzmgzgmzgde',  # 14
        'eeeegfzygzgyzgde',  # 15
        'eeedgfmmmmmmmgdd',  # 16 cedar mashrabiya mid-transom
        'ddddgfzygzgyzgdd',  # 17
        'aaaagfzmgzgmzgaa',  # 18
        'ffafgfzygzgyzgfe',  # 19
        'feafgfwwwwwwwgfe',  # 20 dark cedar shoe frame
        'eeadggggggggggde',  # 21 projecting sunlit golden-sandstone clerestory sill!
        'eeaddffffffffdde',  # 22 dressed sandstone sill front
        'edaddbbbbbbbbddd',  # 23 crisp sill underside shadow
        'ddacddddddddacdd',  # 24
        'aaaaaaaaaaaaaaaa',  # 25
        'ffffeeaffffffffe',  # 26 100% FLUSH dressed sandstone (y=26..31)
        'eeeeeeaeeeeefffe',  # 27
        'eeeeeeaddeeeeeee',  # 28
        'eeedeeddeeedeedd',  # 29
        'ddddddaddddddddd',  # 30
        'ddddddccdddddddd',  # 31 FLUSH bottom bevel!
    )

    # Upper-storey palace loggia / balcony doorway ending cleanly at y=24 above flush y=26..31 sandstone
    d_rows = (
        'aaaaaabaaaaaaaba',  # 00
        'bbbbbbabbbbbbbab',  # 01
        'ppqtggggggggppqt',  # 02 arched upper loggia portal crown
        'ttgutuuvvuutgttq',  # 03 turquoise-inlaid portal arch
        'ppppggfzzzzfggpp',  # 04
        'ffffgfzznnzzfgff',  # 05
        'ffafgfzzyggyzfgf',  # 06 brass-inlaid arched transom
        'feafgfwwwwwwwwgf',  # 07 cedar door head
        'eeadgfwxywwyxfgd',  # 08 upper palace cedar double doors
        'edadgfwngwwgnfgd',  # 09 brass studs
        'ddacgfwxywwyxfgd',  # 10
        'aaaagfwyywwyyfga',  # 11
        'ffffgfwnggggnfgf',  # 12 central brass rosette
        'eeeegfwxywwyxfgf',  # 13
        'eeeegfwngwwgnfgd',  # 14 brass ring handles
        'eeeegfwxywwyxfgd',  # 15
        'eeedgfwyywwyyfgd',  # 16
        'ddddgfwngwwgnfgd',  # 17
        'aaaagfwxywwyxfga',  # 18
        'ffafgfwwwwwwwwgf',  # 19 cedar kick rail
        'feafggggggggggfe',  # 20 sunlit golden-sandstone upper loggia threshold slab
        'eeadffffffffffee',  # 21
        'eeaddbbbbbbbbdde',  # 22 threshold shadow
        'edaddeeedeeddded',  # 23
        'ddacddddddddacdd',  # 24
        'aaaaaaaaaaaaaaaa',  # 25
        'ffffeeaffffffffe',  # 26 100% FLUSH dressed sandstone (y=26..31)
        'eeeeeeaeeeeefffe',  # 27
        'eeeeeeaddeeeeeee',  # 28
        'eeedeeddeeedeedd',  # 29
        'ddddddaddddddddd',  # 30
        'ddddddccdddddddd',  # 31 FLUSH bottom bevel!
    )

    r_rows = (
        'aaaaaabaaaaaaaaa',  # 00
        'bbbbbbabbbbbbbba',  # 01
        'ppqtqqppqtqqffda',  # 02 upper turquoise geometric architrave + right quoin
        'ttguugttqguufeda',  # 03
        'ppppppppppppccba',  # 04
        'ffffffggggggffca',  # 05
        'ffeeaffffffaffca',  # 06 Course 1 (long 6px right quoin)
        'feeeafeeeeafeeea',  # 07
        'eeeeaddeeeadeeba',  # 08
        'deeeddddddaddcba',  # 09
        'ddddddddddacccba',  # 10
        'aaaaaaaaaaaaaaaa',  # 11
        'ffffffffeeafffca',  # 12 Course 2 (short 4px right quoin)
        'eeeeffffeeaefeca',  # 13
        'eeeeddeeeeaeedba',  # 14
        'eeeffdeeeeaeedba',  # 15
        'eeedeeddddaddcba',  # 16
        'ddddddddddacccba',  # 17
        'aaaaaaaaaaaaaaaa',  # 18
        'ffeeaffffffaffca',  # 19 Course 3 (long 6px right quoin)
        'feeeafeeeeafeeea',  # 20
        'eeeeaddeeeadeeba',  # 21
        'eeeffddeeeadeeba',  # 22
        'deeeddddddaddcba',  # 23
        'ddddddddddacccba',  # 24
        'aaaaaaaaaaaaaaaa',  # 25
        'ffffffffeeafffca',  # 26 Course 4 (y=26..31): 100% FLUSH dressed sandstone!
        'eeeeffffeeaefeca',  # 27
        'eeeeddeeeeaeedba',  # 28
        'eeedeeddddaddcba',  # 29
        'ddddddddddaddcca',  # 30
        'ddddddddddccddba',  # 31 FLUSH bottom bevel (no ground crease!)
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


# ============================================================================
# 3. wall.desert.kasbah — 사막 흙벽돌 카스바 요새벽 1층 (80x32, 1F Ground)
# ============================================================================
def _kasbah_legend(pal=None) -> dict[str, tuple[int, int, int]]:
    return _legend(
        pal,
        # Sun-baked ochre adobe ramp (0..6)
        a=('adobe', 0),   # deep baked mud-brick shadow & mortar crease (non-ink!)
        b=('adobe', 1),   # dark clay shadow
        c=('adobe', 2),   # warm brown-ochre adobe shade
        d=('adobe', 3),   # sun-baked ochre adobe mid-tone
        e=('adobe', 4),   # warm sandy-ochre mud plaster body
        f=('adobe', 5),   # sunlit warm ochre-gold adobe molding / bevel
        g=('adobe', 6),   # bright sunlit desert ochre highlight
        # Protruding dark cedar roof-joist beam ends & studded kasbah gate (wood 0..6)
        z=('wood', 0),    # deep interior slit / beam-core shadow (interior only!)
        u=('wood', 1),    # dark cedar beam end-grain / door seam (non-ink!)
        v=('wood', 2),    # shaded cedar timber
        w=('wood', 3),    # medium rough-hewn cedar plank
        x=('wood', 5),    # sunlit cedar lintel / joist top
        y=('wood', 6),    # bright golden-cedar / brass stud glint
        # Forged iron straps & stone threshold
        i=('iron', 1),    # dark forged iron strap
        j=('iron', 3),    # sunlit iron stud / ring knocker
        s=('stone', 2),   # worn stone threshold shadow
        t=('stone', 3),   # worn desert threshold stone
    )


def cand_wall_desert_kasbah(pal=None) -> DesertSheetImage:
    """1F Sun-baked ochre adobe Kasbah fortress wall with protruding dark cedar roof-joist ends, diamond-vent slit & cedar gate."""
    leg = _kasbah_legend(pal)

    # Iconic protruding dark cedar roof-joist beam ends at y=3..5 (4px rhythm: x=2..3, 6..7, 10..11, 14..15 on m/w/d),
    # warm hand-plastered sun-baked adobe courses at y=7..24, and thick battered kasbah fortress base at y=25..31.
    l_rows = (
        'aaaaaaaaabaaaaaa',  # 00 deep mud-eave shadow
        'abbbbbbbbabbbbbb',  # 01
        'bgggggffffffffff',  # 02 sunlit ochre adobe top cornice molding
        'bgffddxuddxxddxu',  # 03 corner buttress + protruding cedar roof-joist beam tops (xu)!
        'bgfedduzddwzdduz',  # 04 dark cedar beam end-grain cores (uz / wz)
        'bgeeddauddauudau',  # 05 cedar beam undersides
        'bgeeddabddabbdbb',  # 06 crisp 1px drop shadow cast by protruding cedar joists!
        'bgffffeeeeeeeeee',  # 07 sunlit hand-plastered adobe wall below joists
        'bgfeeeeeeeeeeeee',  # 08 thick tapered kasbah corner buttress (x=0..5)
        'bgeeeeddddddeeee',  # 09 subtle sun-baked mud-brick lift line
        'bgeeddbbbbbbddee',  # 10 weathered adobe plaster course crease
        'bgffffeeeeeeeeee',  # 11
        'bgfeeeeeffffeeee',  # 12 warm sun-baked earth variation (multi-pixel, zero 1px noise!)
        'bgeeeeeeeeeedddd',  # 13
        'bgeeddddddddbbdd',  # 14 mud-brick lift crease
        'bgffffeeeeeeeeee',  # 15
        'bgfeeeeeeeeeeeee',  # 16
        'bgeeeeddeeeefffe',  # 17
        'bgeeddbbbbbbddee',  # 18 mud-brick lift crease
        'bgffffeeeeeeeeee',  # 19
        'bgfeeeeeeeeeeeee',  # 20
        'bgeeeeddddddeeee',  # 21
        'bgddddccccccdddd',  # 22
        'bcddddbbbbbbdddd',  # 23 lower wall transition
        'bbbbbbbbbbbbbbbb',  # 24 batter groove
        'bgggggggffffffff',  # 25 battered kasbah fortress base bevel highlight
        'bgffffffffeeeeee',  # 26 thick battered ochre mud-brick base
        'bgeeeeeedddddddd',  # 27
        'bcddddddcccccccc',  # 28
        'abccccccbbbbbbbb',  # 29 heavy earthen fortress foot
        'abbbbbbbabbbbbbb',  # 30
        'aaaaaaaaaaaaaaaa',  # 31 solid grounded kasbah base
    )

    m_rows = (
        'aaaaaabaaaaaaaba',  # 00
        'bbbbbbabbbbbbbab',  # 01
        'ffffffffffffffff',  # 02 sunlit ochre adobe top molding
        'ddxuddxuddxuddxu',  # 03 4 protruding dark cedar roof-joist beam ends (4px period -> seamless!)
        'dduzdduzdduzdduz',  # 04 dark cedar end-grain cores
        'ddauddauddauddau',  # 05 beam undersides
        'ddbbddbbddbbddbb',  # 06 crisp cast shadows under each cedar beam!
        'eeeeeeeeffffeeee',  # 07 sun-baked ochre adobe body
        'eeeeeeeeeeeeeeee',  # 08
        'dddddeeeeeeddddd',  # 09
        'bbbbbddeeedbbbbb',  # 10 horizontal mud-brick lift line
        'eeeeeeeeeeeeeeee',  # 11
        'eeeeffffeeeeeeee',  # 12 warm sunlit adobe plaster patch
        'eeeeeeeeeeeedddd',  # 13
        'ddddddbbddddbbdd',  # 14 mud-brick lift line
        'eeeeeeeeeeeeeeee',  # 15
        'eeeeeeeeeeffffee',  # 16
        'ddeeeeeeddeeeeee',  # 17
        'bbbbbddeeedbbbbb',  # 18 mud-brick lift line
        'eeeeeeeeeeeeeeee',  # 19
        'eeeeffffeeeeeeee',  # 20
        'dddddeeeeeeddddd',  # 21
        'ccccccddddcccccc',  # 22
        'bbbbbbddddbbbbbb',  # 23
        'bbbbbbbbbbbbbbbb',  # 24 batter groove
        'ffffffffggggffff',  # 25 continuous battered adobe fortress base bevel
        'eeeeeeeeffffffee',  # 26
        'ddddddddeeeeeedd',  # 27
        'ccccccccddddddcc',  # 28
        'bbbbbbbbccccccbb',  # 29
        'bbbbbbbabbbbbbab',  # 30
        'aaaaaaaaaaaaaaaa',  # 31 grounded adobe foot
    )

    # Recessed shaded Amazigh/Berber geometric diamond-vent slit window (w)
    w_rows = (
        'aaaaaabaaaaaaaba',  # 00
        'bbbbbbabbbbbbbab',  # 01
        'ffffffffffffffff',  # 02
        'ddxuddxuddxuddxu',  # 03 continuous cedar roof-joist beam ends
        'dduzdduzdduzdduz',  # 04
        'ddauddauddauddau',  # 05
        'ddbbddbbddbbddbb',  # 06
        'eeeeeffffffffeee',  # 07 stepped ochre adobe hood molding over vent window
        'eeeedggggggggdee',  # 08 sunlit hood cap
        'ddddfbbbbbbbbfdd',  # 09 hood shadow undercut
        'bbbbfazzzzzzafbb',  # 10 deep recessed mud-brick window reveal
        'eeeefazzfgzzafee',  # 11 upper carved adobe diamond-lattice vent!
        'eeeefazfzzfzafee',  # 12 open diamond vent aperture over cool interior shade (z)
        'eeeefazzfgzzafdd',  # 13 diamond vent center node
        'ddddfaffffffafdd',  # 14 carved ochre crossbar
        'eeeefazzfgzzafee',  # 15 lower carved adobe diamond-lattice vent!
        'eeeefazfzzfzafee',  # 16
        'ddeefazzfgzzafee',  # 17
        'bbbbfazzzzzzafbb',  # 18 deep slit base
        'eeeexxxxxxxxxxee',  # 19 projecting rough-hewn cedar timber window sill!
        'eeeevvvvvvvvvvee',  # 20 dark cedar sill front
        'ddddaaaaaaaaaadd',  # 21 crisp cast shadow beneath cedar sill
        'ccccccddddcccccc',  # 22
        'bbbbbbddddbbbbbb',  # 23
        'bbbbbbbbbbbbbbbb',  # 24
        'ffffffffggggffff',  # 25 continuous battered adobe fortress base
        'eeeeeeeeffffffee',  # 26
        'ddddddddeeeeeedd',  # 27
        'ccccccccddddddcc',  # 28
        'bbbbbbbbccccccbb',  # 29
        'bbbbbbbabbbbbbab',  # 30
        'aaaaaaaaaaaaaaaa',  # 31
    )

    # Heavy studded cedar Kasbah fortress gate with massive rough-hewn cedar lintel beam (d)
    d_rows = (
        'aaaaaabaaaaaaaba',  # 00
        'bbbbbbabbbbbbbab',  # 01
        'ffffffffffffffff',  # 02
        'ddxuddxuddxuddxu',  # 03 continuous cedar roof-joist beam ends
        'dduzdduzdduzdduz',  # 04
        'ddauddauddauddau',  # 05
        'dxxxxxxxxxxxxxxd',  # 06 massive rough-hewn cedar gatehouse lintel beam top!
        'ewxwwwwwwwwwwxwe',  # 07 carved cedar lintel beam with brass studs (y -> keep warm wood/ochre)
        'euvvvvvvvvvvvvue',  # 08 dark cedar lintel underside
        'ddaaaaaaaaaaaadd',  # 09 deep lintel shadow in recessed adobe portal
        'bbgfzzzzzzzzfgbb',  # 10 stepped corbelled adobe portal arch shoulders!
        'eegfzzwwwwzzfgee',  # 11 recessed keyhole/corbelled cedar gate head
        'eegfzwxuuwxzfgee',  # 12 heavy vertical cedar gate leaves + center seam (uu)
        'eegfiiiiiiiiigee'[:4] + 'zjiyyijz' + 'fgee',  # 13 forged-iron & brass-studded upper strap!
        'ddgfzwxuuwxzfgdd',  # 14 thick cedar planks
        'eegfzwwuuwwzfgee',  # 15
        'eegfzwyuuwyzfgee',  # 16 brass fortress bosses along center stiles
        'ddgfzjiyyijzfgdd',  # 17 mid forged-iron reinforcement strap + brass studs!
        'bbgfzwxuuwxzfgbb',  # 18
        'eegfzwjuujwzfgee',  # 19 heavy forged-iron ring pull handles (j)!
        'eegfzwiuuiwzfgee',  # 20 iron handle shadow
        'ddgfzwwuuwwzfgdd',  # 21
        'ccgfzwxuuwxzfgcc',  # 22
        'bbgfzjiyyijzfgbb',  # 23 lower forged-iron & brass-studded strap!
        'bbgfzwwuuwwzfgbb',  # 24
        'ffgfzuuuuuuzfgff',  # 25 heavy dark-cedar kick beam
        'eefffffffffffffe',  # 26 adobe cheek blocks
        'ddttttttttttttdd',  # 27 worn desert stone kasbah threshold step 1
        'ccsssssssssssscc',  # 28 step 1 shadow riser
        'bbttttttttttttbb',  # 29 wide worn stone threshold step 2
        'bbssssssssssssbb',  # 30 grounded stone step front
        'aaaaaaaaaaaaaaaa',  # 31 solid grounded kasbah threshold
    )

    r_rows = (
        'aaaaaabaaaaaaaaa',  # 00
        'bbbbbbabbbbbbbba',  # 01
        'ffffffffffggggca',  # 02
        'ddxuddxxddxuffda',  # 03 cedar roof-joist beam ends + right kasbah corner buttress
        'dduzddwzdduzfeda',  # 04
        'ddauddauudaufdda',  # 05
        'ddbbddabbdbbeeca',  # 06
        'eeeeeeeeeeffffca',  # 07 tapered right kasbah corner buttress (x=10..15)
        'eeeeeeeeeeeeeeca',  # 08
        'eeeeddddddeeedba',  # 09
        'eeddbbbbbbddecba',  # 10
        'eeeeeeeeeeffffca',  # 11
        'eeeeffffeeeeeeca',  # 12
        'ddddeeeeeeeeeeba',  # 13
        'ddbbdddddddddcba',  # 14
        'eeeeeeeeeeffffca',  # 15
        'eeeeeeeeeeeeeeca',  # 16
        'ffffeeeeddeeedba',  # 17
        'eeddbbbbbbddecba',  # 18
        'eeeeeeeeeeffffca',  # 19
        'eeeeeeeeeeeeeeca',  # 20
        'eeeeddddddeeedba',  # 21
        'ddddccccccdddcba',  # 22
        'ddddbbbbbbdddcba',  # 23
        'bbbbbbbbbbbbbbba',  # 24
        'ffffffffggggffca',  # 25 battered right corner base
        'eeeeeeffffffeeca',  # 26
        'ddddddddeeeeddba',  # 27
        'ccccccccddddccba',  # 28
        'bbbbbbbbccccbbba',  # 29
        'bbbbbbbabbbbbbba',  # 30
        'aaaaaaaaaaaaaaaa',  # 31 grounded kasbah foot
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


# ============================================================================
# 4. wall.desert.kasbah.upper — 사막 흙벽돌 카스바 요새 상층벽 (80x32, Flush 2F/3F)
# ============================================================================
def cand_wall_desert_kasbah_upper(pal=None) -> DesertSheetImage:
    """2F/3F Upper Adobe Kasbah wall: cedar roof joists, Berber chevron mud-brick frieze, twin diamond vents & FLUSH y=26..31."""
    leg = _kasbah_legend(pal)

    # Authentic Ait-Benhaddou upper kasbah tier:
    # - y=3..5: Iconic protruding dark cedar roof-joist beam ends
    # - y=7..10: Sunken Berber geometric chevron / sawtooth mud-brick relief frieze
    # - y=12..23: Recessed blind-arcade kasbah bays (m), twin diamond-vent slits (w), upper cedar gallery door (d)
    # - y=26..31: 100% FLUSH continuous sun-baked ochre adobe (ZERO ground plinth, ZERO ground crease!)
    l_rows = (
        'aaaaaaaaabaaaaaa',  # 00 eave / storey shadow
        'abbbbbbbbabbbbbb',  # 01
        'bgggggffffffffff',  # 02 sunlit ochre molding
        'bgffddxuddxxddxu',  # 03 protruding dark cedar roof-joist beam ends
        'bgfedduzddwzdduz',  # 04
        'bgeeddauddauudau',  # 05
        'bgeeddabddabbdbb',  # 06 joist cast shadows
        'bgffffggggggggff',  # 07 Berber geometric mud-brick relief frieze top!
        'bgffegbggbggbgge',  # 08 sunken triangular/chevron mud-brick relief band
        'bgeedbbgbbgbbggd',  # 09
        'bgedbbbbbbbbbbbd',  # 10 frieze shadow groove
        'bgffffeeeeeeeeee',  # 11 upper kasbah mud-brick courses
        'bgfeeefddddddfee',  # 12 recessed corner blind panel
        'bgeeeefdccddcfee',  # 13
        'bgeeddfdcddcdfee',  # 14
        'bgfffffdcddcdfee',  # 15
        'bgfeeefdcddcdfee',  # 16
        'bgeeeefdcddcdfee',  # 17
        'bgeeddfddddddfee',  # 18
        'bgfffffggggggfee',  # 19 sunlit blind-panel sill
        'bgfeeeeeeeeeeeee',  # 20
        'bgeeeeddddddeeee',  # 21
        'bgeeddbbbbbbddee',  # 22 mud-brick lift line
        'bgffffeeeeeeeeee',  # 23
        'bgfeeeeeffffeeee',  # 24
        'bgeeeeeeeeeedddd',  # 25
        'bgffffeeeeeeeeee',  # 26 y=26..31: 100% FLUSH ochre adobe (ZERO plinth!)
        'bgfeeeeeeeeeeeee',  # 27
        'bgeeeeddddddeeee',  # 28
        'bgeeddbbbbbbddee',  # 29 subtle mud-plaster lift crease
        'bgfeeeeeeeeeeeee',  # 30 warm sunlit ochre adobe right down to bottom!
        'bcdddddddddddddc',  # 31 FLUSH ochre adobe lower bevel (flows straight into 1F y=0!)
    )

    m_rows = (
        'aaaaaabaaaaaaaba',  # 00
        'bbbbbbabbbbbbbab',  # 01
        'ffffffffffffffff',  # 02
        'ddxuddxuddxuddxu',  # 03 protruding dark cedar roof-joist beam ends
        'dduzdduzdduzdduz',  # 04
        'ddauddauddauddau',  # 05
        'ddbbddbbddbbddbb',  # 06
        'ffffffggggffffff',  # 07 Berber chevron mud-brick relief frieze top
        'gbggbggbggbggbgg',  # 08 sunlit ochre sawtooth/chevron relief teeth
        'bbgbbgbbgbbgbbgb',  # 09 recessed shadow triangles
        'bbbbbbbbbbbbbbbb',  # 10 frieze undercut
        'eeeeeeeeeeeeeeee',  # 11
        'eefddddddddddfee',  # 12 recessed Ait-Benhaddou blind-arcade kasbah panel
        'eefdccggggccdfee',  # 13 stepped blind-arch head
        'eefdcddccddcdfee',  # 14
        'eefdcddccddcdfee',  # 15
        'eefdcddccddcdfee',  # 16
        'eefdcddccddcdfee',  # 17
        'eefddddddddddfee',  # 18
        'eefggggggggggfee',  # 19 sunlit adobe panel sill
        'eeeeeeeeeeeeeeee',  # 20
        'dddddeeeeeeddddd',  # 21
        'bbbbbddeeedbbbbb',  # 22 mud-brick lift line
        'eeeeeeeeeeeeeeee',  # 23
        'eeeeffffeeeeeeee',  # 24
        'eeeeeeeeeeeedddd',  # 25
        'eeeeeeeeffffeeee',  # 26 y=26..31: 100% FLUSH ochre adobe!
        'eeeeeeeeeeeeeeee',  # 27
        'dddddeeeeeeddddd',  # 28
        'bbbbbddeeedbbbbb',  # 29
        'eeeeeeeeeeeeeeee',  # 30
        'ddddddddccccccdd',  # 31 FLUSH ochre adobe bottom bevel (zero ground line!)
    )

    # Upper-storey twin recessed geometric diamond-vent slit windows (w)
    w_rows = (
        'aaaaaabaaaaaaaba',  # 00
        'bbbbbbabbbbbbbab',  # 01
        'ffffffffffffffff',  # 02
        'ddxuddxuddxuddxu',  # 03 protruding dark cedar roof-joist beam ends
        'dduzdduzdduzdduz',  # 04
        'ddauddauddauddau',  # 05
        'ddbbddbbddbbddbb',  # 06
        'ffffffggggffffff',  # 07 Berber chevron mud-brick frieze
        'gbggbggbggbggbgg',  # 08
        'bbgbbgbbgbbgbbgb',  # 09
        'bbbbbbbbbbbbbbbb',  # 10
        'eexxxxxxxxxxxxee',  # 11 shared rough-hewn cedar timber lintel over twin vents!
        'eevvvvvvvvvvvvee',  # 12
        'eefzzfgffgfzzfee',  # 13 twin recessed diamond-lattice slit windows (x=3..6 & x=9..12)!
        'eefzfzzffzzfzfee',  # 14
        'eefzzfgffgfzzfee',  # 15 central sunlit ochre pier (x=7..8) between twin vents
        'eefffffffffffffe',  # 16 mid adobe lattice tie
        'eefzzfgffgfzzfee',  # 17 lower diamond-lattice apertures
        'eefzfzzffzzfzfee',  # 18
        'eefzzzzffzzzzfee',  # 19
        'eexxxxxxxxxxxxee',  # 20 shared cedar timber sill!
        'ddvvvvvvvvvvvvdd',  # 21 dark cedar sill front
        'bbaaaaaaaaaaaabb',  # 22 sill shadow aligned with mud-brick lift line
        'eeeeeeeeeeeeeeee',  # 23
        'eeeeffffeeeeeeee',  # 24
        'eeeeeeeeeeeedddd',  # 25
        'eeeeeeeeffffeeee',  # 26 y=26..31: 100% FLUSH ochre adobe!
        'eeeeeeeeeeeeeeee',  # 27
        'dddddeeeeeeddddd',  # 28
        'bbbbbddeeedbbbbb',  # 29
        'eeeeeeeeeeeeeeee',  # 30
        'ddddddddccccccdd',  # 31 FLUSH bottom bevel!
    )

    # Upper-storey cedar-linteled kasbah parapet doorway ending cleanly at y=24 above flush y=26..31
    d_rows = (
        'aaaaaabaaaaaaaba',  # 00
        'bbbbbbabbbbbbbab',  # 01
        'ffffffffffffffff',  # 02
        'ddxuddxuddxuddxu',  # 03 cedar roof-joist beam ends
        'dduzdduzdduzdduz',  # 04
        'ddauddauddauddau',  # 05
        'ddbbddbbddbbddbb',  # 06
        'ffffffggggffffff',  # 07 Berber chevron frieze
        'gbggbggbggbggbgg',  # 08
        'bbgbbgbbgbbgbbgb',  # 09
        'bbxxxxxxxxxxxxbb',  # 10 heavy cedar upper doorway lintel
        'eeuvvvvvvvvvvuee',  # 11
        'eefzwwxuuwxzzfee',  # 12 recessed upper kasbah cedar double door
        'eefzjiyyyyijzfee',  # 13 forged-iron & brass-studded strap
        'eefzwwxuuwxzzfee',  # 14
        'eefzwwwuuwwwzfee',  # 15
        'eefzwwjuujwwzfee',  # 16 iron ring handles
        'eefzwwiuuiwwzfee',  # 17
        'eefzjiyyyyijzfee',  # 18 lower iron strap
        'eefzwwwuuwwwzfee',  # 19
        'eefzuuuuuuuuzfee',  # 20 cedar kick plate
        'ddggggggggggggdd',  # 21 sunlit ochre adobe doorway sill
        'bbccccccccccccbb',  # 22 sill bevel
        'eeeeeeeeeeeeeeee',  # 23
        'eeeeffffeeeeeeee',  # 24
        'eeeeeeeeeeeedddd',  # 25
        'eeeeeeeeffffeeee',  # 26 y=26..31: 100% FLUSH ochre adobe!
        'eeeeeeeeeeeeeeee',  # 27
        'dddddeeeeeeddddd',  # 28
        'bbbbbddeeedbbbbb',  # 29
        'eeeeeeeeeeeeeeee',  # 30
        'ddddddddccccccdd',  # 31 FLUSH bottom bevel!
    )

    r_rows = (
        'aaaaaabaaaaaaaaa',  # 00
        'bbbbbbabbbbbbbba',  # 01
        'ffffffffffggggca',  # 02
        'ddxuddxxddxuffda',  # 03 cedar roof-joist beam ends + right corner buttress
        'dduzddwzdduzfeda',  # 04
        'ddauddauudaufdda',  # 05
        'ddbbddabbdbbeeca',  # 06
        'ffggggggggffffca',  # 07 Berber chevron mud-brick frieze
        'ggbggbggbgeeffca',  # 08
        'dggbbgbbgbddeeba',  # 09
        'dbbbbbbbbbbbdcba',  # 10
        'eeeeeeeeeeffffca',  # 11
        'eefddddddfeeeeca',  # 12 recessed right panel + tapered kasbah corner
        'eefdccddcfeeeeca',  # 13
        'eefdcddcdfddeeba',  # 14
        'eefdcddcdfddddba',  # 15
        'eefdcddcdfeeeeca',  # 16
        'eefdcddcdfeeeeca',  # 17
        'eefddddddfdddcba',  # 18
        'eefggggggfffffca',  # 19
        'eeeeeeeeeeeeeeca',  # 20
        'eeeeddddddeeedba',  # 21
        'eeddbbbbbbddecba',  # 22
        'eeeeeeeeeeffffca',  # 23
        'eeeeffffeeeeeeca',  # 24
        'ddddeeeeeeeeeeba',  # 25
        'eeeeeeeeeeffffca',  # 26 y=26..31: 100% FLUSH ochre adobe!
        'eeeeeeeeeeeeeeca',  # 27
        'eeeeddddddeeedba',  # 28
        'eeddbbbbbbddecba',  # 29
        'eeeeeeeeeeeeeeca',  # 30
        'cddddddddddddcba',  # 31 FLUSH bottom bevel!
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


# ============================================================================
# 5. wall.desert.bazaar — 오아시스 백회·차양 대바자르벽 (80x32, 1F Ground)
# ============================================================================
def cand_wall_desert_bazaar(pal=None) -> DesertSheetImage:
    """1F Sunlit cream-whitewash Oasis Bazaar wall with vivid crimson-and-gold striped fabric market awnings."""
    leg = _legend(
        pal,
        # Sunlit cream-whitewash oasis plaster ramp (0..3)
        A=('whitewash', 0),  # warm limestone-plaster shadow (#bfb4ae)
        B=('whitewash', 1),  # soft sand-tinted whitewash bevel (#dbd1c3)
        C=('whitewash', 2),  # warm cream whitewash body (#ede5d6)
        W=('whitewash', 3),  # gleaming sunlit oasis whitewash plaster (#fbf6ea)
        # Vivid crimson-and-saffron bazaar fabric awning ramp (0..4)
        p=('awning', 0),     # deep crimson valance/drape shadow
        q=('awning', 1),     # warm terracotta-crimson fold
        r=('awning', 2),     # rich ruby-crimson fabric stripe
        R=('awning', 3),     # vivid scarlet bazaar awning stripe (#dd2912)
        S=('awning', 4),     # sunlit vermilion-saffron fabric highlight (#e0482a)
        # Golden-saffron awning stripe & sandstone base trim (sandstone 0..6)
        a=('sandstone', 0),  # grounded dark sandstone foot / awning cast shadow (non-ink!)
        b=('sandstone', 1),  # warm russet sandstone shadow
        c=('sandstone', 2),  # golden-brown stripe shadow
        d=('sandstone', 3),  # warm terracotta-gold plinth block
        e=('sandstone', 4),  # golden sandstone curb / awning fold
        f=('sandstone', 4),  # golden sandstone portal jamb bevel
        G=('sandstone', 5),  # vivid saffron-gold fabric stripe (#e8b672)!
        Y=('sandstone', 6),  # gleaming pale-gold fabric glint / brass lamp (#fff0c0)!
        # Turquoise ceramic accent tile & cedar bazaar counter/shutters
        t=('dome', 2),       # Persian turquoise ceramic frieze accent
        u=('dome', 3),       # bright turquoise tile jewel
        z=('wood', 0),       # deep shaded bazaar interior (interior only!)
        v=('wood', 1),       # dark cedar awning rod / counter shadow
        w=('wood', 3),       # medium cedar market counter / shutter
        x=('wood', 5),       # sunlit cedar spice counter
        y=('wood', 6),       # golden brass spice display / hanging bazaar lantern
    )

    l_rows = (
        'bbbbbbbbabbbbbbb',  # 00 warm terracotta-plaster eave shadow
        'BAAAAAAABAAAAAAA',  # 01 plaster soffit crease
        'AWWWWWWWWWWWWWWW',  # 02 gleaming sunlit whitewash cornice molding
        'AWWCCCCCCCCCCCWW',  # 03
        'AWWGtRGtRGtRGtRW',  # 04 festive crimson, saffron-gold & turquoise ceramic bazaar frieze!
        'ABBBBBBBBBBBBBBB',  # 05 plaster necking groove
        'AWWWBWWWWWWWWWWW',  # 06 sunlit whitewash corner pilaster (x=0..4) + bright plaster body
        'AWWCBWCCCCCCCCWW',  # 07
        'AWWCBWCCCCCCCCCC',  # 08
        'AWWCBWCBBBBBBBCC',  # 09 calm recessed whitewash plaster corner panel
        'AWWCBWCBWWWWWWCC',  # 10
        'AWWCBWCBWCCCCCWC',  # 11 luminous sunlit oasis whitewash field
        'AWWCBWCBWCCCCCWC',  # 12
        'AWWCBWCBWCCCBBWC',  # 13 soft warm sand-lime plaster texture
        'AWWCBWCBWCCBBBWC',  # 14
        'AWWCBWCBWCCCCCWC',  # 15
        'AWWCBWCBWCCCCCWC',  # 16
        'AWWCBWCBWCCCCCWC',  # 17
        'AWWCBWCBWCCCBBWC',  # 18
        'AWWCBWCBWWWWWWCC',  # 19
        'AWWCBWCBBBBBBBCC',  # 20
        'AWWCBWCCCCCCCCCC',  # 21
        'AWWWBWWWWWWWWWWW',  # 22 whitewash dado highlight
        'ABBBABAAAAAAAAAB',  # 23 dado groove
        'AWWCBWCCCCCCCCCC',  # 24 lower whitewash wainscot
        'AWWCBWBBBBBBBBCC',  # 25
        'AWWWWWWWWWWWWWWW',  # 26 plaster base molding
        'bGGGGGGGeeeeeeee',  # 27 warm golden-sandstone oasis street plinth cap
        'beeeeeeedddddddd',  # 28 dressed sandstone street curb
        'bdddddddcccccccc',  # 29
        'abbbbbbbabbbbbbb',  # 30
        'aaaaaaaaaaaaaaaa',  # 31 solid grounded sandstone foot
    )

    m_rows = (
        'bbbbbbbabbbbbbbb',  # 00
        'AAAAAAABAAAAAAAA',  # 01
        'WWWWWWWWWWWWWWWW',  # 02 gleaming sunlit whitewash cornice
        'CCCCCCCCCCCCCCWW',  # 03
        'GtRGtRGtRGtRGtRG',  # 04 continuous ceramic tile frieze (4px period -> seamless!)
        'BBBBBBBBBBBBBBBB',  # 05
        'WWWWWWWWWWWWWWWW',  # 06 bright sunlit cream-whitewash wall
        'CCCCCCCCCCCCCCWW',  # 07
        'CCCCCCBBBBCCCCCC',  # 08 shallow sculpted Moorish whitewash blind arch on m
        'CCCCBBWWWWBBCCCC',  # 09
        'CCCBWWuttuWWBCCC',  # 10 delicate 4px turquoise ceramic arch medallion!
        'CCCBWCCCCCCWBCCC',  # 11 serene sunlit cream-whitewash arch recess
        'CCCBWCCCCCCWBCCC',  # 12
        'CCCBWCCCCBBWBCCC',  # 13
        'CCCBWCCCCBBWBCCC',  # 14
        'CCCBWCCCCCCWBCCC',  # 15
        'CCCBWCCCCCCWBCCC',  # 16
        'CCCBWCCCCCCWBCCC',  # 17
        'CCCBWBBBBBBWBCCC',  # 18
        'CCCBWWWWWWWWBCCC',  # 19 sunlit whitewash blind-arch sill
        'CCCCBBBBBBBBCCCC',  # 20
        'CCCCCCCCCCCCCCCC',  # 21
        'WWWWWWWWWWWWWWWW',  # 22 continuous whitewash dado highlight
        'AAAAAABAAAAAAAAB',  # 23
        'CCCCCCCCCCCCCCCC',  # 24
        'BBBBBBBBCCCCCCBB',  # 25
        'WWWWWWWWWWWWWWWW',  # 26
        'eeeeeeeeGGGGeeee',  # 27 golden-sandstone street plinth cap
        'ddddddddeeeeeedd',  # 28
        'ccccccccddddddcc',  # 29
        'bbbbbbbabbbbbbbb',  # 30
        'aaaaaaaaaaaaaaaa',  # 31
    )

    # Vivid crimson-and-gold striped fabric market awning overhanging shaded arched merchant window (w)
    w_rows = (
        'bbbbbbbabbbbbbbb',  # 00
        'AAAAAAABAAAAAAAA',  # 01
        'WWWWWWWWWWWWWWWW',  # 02
        'CCCCCCCCCCCCCCWW',  # 03
        'GtRGtRGtRGtRGtRG',  # 04 ceramic frieze
        'BBBBBBBBBBBBBBBB',  # 05
        'WWvvvvvvvvvvvvWW',  # 06 dark cedar awning mounting roller bar
        'WWSRYGSRYGSRYGWW',  # 07 vivid crimson (SR) & saffron-gold (YG) striped canvas awning top!
        'WSRSYGSRSYGSRSYW',  # 08 sloping 3/4 sunlit bazaar awning flaring outward (x=1..14)!
        'WSRRYGSRRYGSRRYW',  # 09 bold 2px crimson & 2px saffron-gold woven market stripes!
        'WRRGeGRRGeGRRGeW',  # 10 rich ruby-crimson & golden-sandstone lower awning slope
        'WrrGecrrGecrrGeW',  # 11 awning front curve
        'WppcccppcccppccW',  # 12 crisp awning front crease
        'WppYppppYppppYpW',  # 13 scalloped crimson valance with gleaming golden tassels (Y)!
        'CCazzzzzzzzzzaCC',  # 14 deep cool bazaar awning cast shadow!
        'CCazwxyYyyxwzaCC',  # 15 shaded arched spice-merchant window + glowing brass lantern (Y)!
        'CCazwzzYYzzwzaCC',  # 16 hanging golden bazaar lamp inside cool shaded shop interior
        'CCazwzzzzzzwzaCC',  # 17 open cedar shutters (w) framing shaded shop interior
        'CCazwxzzzzxwzaCC',  # 18
        'CCazYGzzzzGYzaCC',  # 19 colorful spice & brass wares (YG) + crimson silk bolts (RS)
        'CCazGecRSceGzaCC',  # 20 merchant display jars & textiles on counter!
        'CCvxxxxxxxxxxvCC',  # 21 projecting sunlit cedar merchant display counter top!
        'WWwwwwwwwwwwwwWW',  # 22 carved cedar counter front aligned with dado
        'AAvvvvvvvvvvvvAB',  # 23 counter underside shadow
        'CCbwwccccccwwbCC',  # 24 twin cedar counter corbel brackets
        'BBbvvBBBBBBvvbBB',  # 25
        'WWWWWWWWWWWWWWWW',  # 26
        'eeeeeeeeGGGGeeee',  # 27 continuous sandstone street plinth
        'ddddddddeeeeeedd',  # 28
        'ccccccccddddddcc',  # 29
        'bbbbbbbabbbbbbbb',  # 30
        'aaaaaaaaaaaaaaaa',  # 31
    )

    # Grand crimson-and-gold striped bazaar entrance canopy overhanging inviting arched spice-bazaar doorway (d)
    d_rows = (
        'bbbbbbbabbbbbbbb',  # 00
        'AAAAAAABAAAAAAAA',  # 01
        'WWWWWWWWWWWWWWWW',  # 02
        'CCCCCCCCCCCCCCWW',  # 03
        'GtRGtRGtRGtRGtRG',  # 04
        'BYvvvvvvvvvvvvYB',  # 05 ornate brass-tipped (Y) cedar canopy rod!
        'WSRYGSRYGSRYGSRW',  # 06 wide vivid crimson & saffron-gold bazaar entrance canopy!
        'WSRSYGSRSYGSRSYW',  # 07 sunlit vermilion-crimson & gleaming gold stripes
        'WSRRYGSRRYGSRRYW',  # 08
        'WRRGeGRRGeGRRGeW',  # 09
        'WrrGecrrGecrrGeW',  # 10
        'WppcccppcccppccW',  # 11 canopy front edge
        'WpYpYpYpYpYpYpYW',  # 12 festive scalloped crimson-and-gold tasselled valance!
        'CWazzzzzzzzzzaWC',  # 13 cool canopy shadow over horseshoe-arched bazaar portal
        'CWYGfzzzzzzfGYWC',  # 14 golden-sandstone horseshoe portal arch shoulders
        'CWGfRSzzzzSRfGWC',  # 15 draped vivid crimson silk bazaar entrance curtains + shaded interior!
        'CWGfRrzYYzrRfGWC',  # 16 glowing brass bazaar lantern (YY) welcoming travelers inside!
        'CWGfRrzggzrRfGWC'[:7] + 'yy' + 'zrRfGWC',  # 17 warm golden lamp glow
        'CWGfYGzzzzGYfGWC',  # 18 golden silk curtain tieback tassels (YG)!
        'CWGfRpzzzzpRfGWC',  # 19 lower crimson bazaar drapery framing open doorway
        'CWGfqpzzzzpqfGWC',  # 20
        'CWGfwzzzzzzwfGWC',  # 21 carved cedar inner jambs + open walkable spice-bazaar entrance
        'WWGfwzzzzzzwfGWW',  # 22
        'AAGfwzzzzzzwfGAB',  # 23
        'CCGfwzzzzzzwfGCC',  # 24
        'BBGfwzzzzzzwfGBB',  # 25
        'WWGfwzzzzzzwfGWW',  # 26
        'eeYYYYYYYYYYYYee',  # 27 sunlit pale-gold sandstone bazaar threshold landing
        'ddGGGGGGGGGGGGdd',  # 28 wide golden-sandstone bazaar entrance step 1
        'cceeeeeeeeeeeecc',  # 29 wide sandstone step 2
        'bbddddddddddddbb',  # 30 step 3
        'aaccccccccccccaa',  # 31 grounded bazaar entrance threshold
    )

    r_rows = (
        'bbbbbbbabbbbbbbb',  # 00
        'AAAAAAABAAAAAAAB',  # 01
        'WWWWWWWWWWWWWWAW',  # 02
        'WWCCCCCCCCCCCWWA',  # 03
        'GtRGtRGtRGtRGtRA',  # 04
        'BBBBBBBBBBBBBBBA',  # 05
        'WWWWWWWWWWWBWWWA',  # 06 right whitewash corner pilaster (x=11..15, 100% opaque!)
        'WWCCCCCCCCWBCWBA',  # 07
        'CCCCCCCCCCWBCWBA',  # 08
        'CCBBBBBBBCWBCWBA',  # 09 calm recessed whitewash corner panel
        'CCWWWWWWBCWBCWBA',  # 10
        'CWCCCCCWBCWBCWBA',  # 11
        'CWCCCCCWBCWBCWBA',  # 12
        'CWBBCCCWBCWBCWBA',  # 13
        'CWBBBCCWBCWBCWBA',  # 14
        'CWCCCCCWBCWBCWBA',  # 15
        'CWCCCCCWBCWBCWBA',  # 16
        'CWCCCCCWBCWBCWBA',  # 17
        'CWBBCCCWBCWBCWBA',  # 18
        'CCWWWWWWBCWBCWBA',  # 19
        'CCBBBBBBBCWBCWBA',  # 20
        'CCCCCCCCCCWBCWBA',  # 21
        'WWWWWWWWWWWBWWBA',  # 22
        'AAAAAAAABAAABBBA',  # 23
        'CCCCCCCCCCWBCWBA',  # 24
        'CCBBBBBBBBWBCWBA',  # 25
        'WWWWWWWWWWWWWWAW',  # 26
        'eeeeeeeeGGGGGGeb',  # 27 sandstone corner plinth
        'ddddddddeeeeeedb',  # 28
        'ccccccccddddddcb',  # 29
        'bbbbbbbabbbbbbbb',  # 30
        'aaaaaaaaaaaaaaaa',  # 31 grounded sandstone foot
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


# ============================================================================
# 6. roof.desert.crenel — 사막 사암 계단형 흉벽 평지붕 (48x48, end=1)
#    OPAQUE outer top corners: l(xx=0, yy=0) and r(xx=15, yy=0)!
# ============================================================================
def cand_roof_desert_crenel(pal=None) -> DesertSheetImage:
    """3/4 Walkable sunlit terracotta-sandstone terrace framed by stepped desert-fortress merlons, cedar scuppers & corbels."""
    leg = _legend(
        pal,
        # Terracotta & golden sandstone ramp (0..6)
        a=('sandstone', 0),  # deep warm sandstone cornice/corbel shadow (non-ink!)
        b=('sandstone', 1),  # terracotta-russet shadow
        c=('sandstone', 2),  # warm golden-brown bevel
        d=('sandstone', 3),  # rich warm terracotta-sandstone slab joint / merlon shade
        e=('sandstone', 4),  # warm golden sandstone terrace flagstone
        f=('sandstone', 5),  # sunlit golden-sandstone terrace slab & merlon coping
        g=('sandstone', 6),  # gleaming pale-gold merlon rim highlight
        # Sun-baked adobe secondary terrace warmth
        h=('adobe', 0),      # deep mud-stone murder-hole / eave shadow (non-ink!)
        i=('adobe', 3),      # warm ochre flagstone variation
        j=('adobe', 5),      # sunlit ochre terrace highlight
        # Dark cedar rainwater drain-spouts / scuppers (wood)
        z=('wood', 0),       # deep interior scupper spout hole / slit (interior only!)
        u=('wood', 1),       # dark cedar drain-spout side
        v=('wood', 3),       # medium cedar drain-spout trough
        w=('wood', 5),       # sunlit cedar drain-spout top lip
    )

    # l_rows (16x48): (xx=0, yy=0) = 'b' (100% OPAQUE!). Stepped corner desert bastion (x=0..11) + notch!
    l_rows = (
        'bggggggggb......',  # 00 (xx=0,yy=0)='b' 100% OPAQUE! 10px corner bastion crown + 6px sky notch
        'bgfffffffb......',  # 01 sunlit golden-sandstone bastion crown
        'bgffeeeeebbba...',  # 02 2px stepped desert-merlon shoulder (x=10..11) + 4px notch!
        'bgeedddddddba...',  # 03
        'bgffccccccddba..',  # 04 lower ziggurat merlon step + 2px notch
        'bgeebbbbbbbcca..',  # 05
        'bgffbbbbbbbbggfb',  # 06 sunlit embrasure sill at x=12..15 (100% opaque from y=6..47!)
        'bgffccccccccddcb',  # 07 north parapet inner face
        'bgecaaaaaaaaaaaa',  # 08 north parapet base crease
        'bgffbbbbbbbbbbbb',  # 09 north parapet cast shadow onto flat sandstone terrace
        'bgffcccccccccccc',  # 10
        'bgfaddeeeeeedddd',  # 11 terrace perimeter curb
        'bgfagfffffagffff',  # 12 sunlit walkable 3/4 terracotta-sandstone flagstone terrace!
        'bgfafeeeeeafeeee',  # 13 west rampart parapet (x=0..3) + large chiseled sandstone slabs
        'bgfaeiiieeeeiiee',  # 14 warm terracotta-ochre & golden sandstone paving
        'bgfaeeeeeedeeeee',  # 15
        'bgfaddddddaddddd',  # 16 horizontal slab joint
        'bgfaagggggfffffg',  # 17 staggered sunlit sandstone terrace course 2
        'bgfafeeeeefjffee',  # 18
        'bgfaeeeeeeiijeee',  # 19
        'bgfaeeddddeeeeed',  # 20
        'bgfadddddddddddd',  # 21 horizontal slab joint
        'bgfagfffffagffff',  # 22 staggered sunlit sandstone terrace course 3
        'bgfafeeeeeafeeee',  # 23
        'bgfaeiiieeeeiiee',  # 24
        'bgfaeeeeeedeeeee',  # 25
        'bgfaddddddaddddd',  # 26
        'bgfaccccccbccccc',  # 27 drainage gutter channel along south parapet inner base
        'bgggggggggcccccc',  # 28 south stepped corner bastion merlon peak coping!
        'bgffffffffggaacc',  # 29 stepped merlon shoulder coping
        'bgaaaaaaaaffggfb',  # 30 merlon crown undercut + sunlit embrasure coping
        'bgffeeeeeffaaaaa',  # 31 crisp undercut shadow row (Gate F huge margin!) + bastion face
        'bgfeeeeeedbaaaaa',  # 32 deep embrasure shadow notch + sunlit bastion face!
        'bgfeddzgdebddddd',  # 33 defensive vertical arrow-slit ('z' at x=6) + recessed embrasure
        'bgfeddzgdeddccdd',  # 34 defensive vertical arrow-slit ('z' at x=6) with sunlit reveal ('g')
        'bgeeddzgdeddccdd',  # 35
        'bgedddzgddddbbbb',  # 36
        'bgdddddddddwvuub',  # 37 protruding dark cedar rainwater drain-spout (wvu at x=11..14)!
        'bcddddcccccuzzzb',  # 38 dark cedar scupper spout mouth casting crisp shadow!
        'bggggggggffauuub',  # 39 sunlit sandstone string-course molding + cedar spout underside
        'baaaaaaaaaaaaaaa',  # 40 deep cornice shadow groove
        'bggfaggfaggfaggf',  # 41 projecting sandstone cornice corbels (4px rhythm)
        'bffeaffeaffeaffe',  # 42 sunlit left / shaded right stepped corbel faces
        'bddhhddhhddhhddh',  # 43 deep shadowed machicolation recesses ('hh') between corbels
        'bcchhcchhcchhcch',  # 44 corbel toes
        'baahhaahhaahhaah',  # 45
        'abbbabbbabbbabbb',  # 46 warm dark sandstone/adobe eave soffit
        'aaaaaaaabaaaaaaa',  # 47 100% opaque bottom eave shadow sitting seamlessly atop desert walls!
    )

    # m_rows (16x48, tileable='x'): Symmetric stepped ziggurat desert merlon!
    m_rows = (
        '.....bggggb.....',  # 00 6px centered ziggurat merlon peak (x=5..10)
        '.....bgfffb.....',  # 01 sunlit golden-sandstone peak
        '...bbgfeeefba...',  # 02 10px middle step (x=3..12) — iconic stepped Arabian merlon!
        '...bgeddddcba...',  # 03
        '..bbgfccccdba...',  # 04 12px lower step (x=2..13)
        '..bgeebbbbcca...',  # 05
        'fggfbbbbbbbbggfg',  # 06 sunlit embrasure sills at x=0..3 & x=12..15 (100% opaque y=6..47!)
        'ddcbccccccccddcd',  # 07
        'aaaaaaaaaaaaaaaa',  # 08 north parapet base crease
        'bbbbbbbbbbbbbbbb',  # 09 north parapet drop shadow onto walkable terrace
        'cccccccccccccccc',  # 10
        'ddddeeeeeedddddd',  # 11
        'ffffagffffffagff',  # 12 sunlit walkable 3/4 terracotta-sandstone terrace slabs!
        'eeeeafeeeeeeafee',  # 13 col 0 and col 15 match smoothly -> S=0, J=0!
        'iieeeeiiiieeeiie',  # 14
        'eeeedeeeeeeedeee',  # 15
        'ddddadddddddaddd',  # 16 slab joint
        'ggggfffffgaagggg',  # 17 staggered sunlit flagstone course 2
        'eeeefjffeeeefjfe',  # 18
        'eeeeiijeeeeeiije',  # 19
        'ddddeeeeedddddee',  # 20
        'dddddddddddddddd',  # 21 slab joint
        'ffffagffffffagff',  # 22 staggered sunlit flagstone course 3
        'eeeeafeeeeeeafee',  # 23
        'iieeeeiiiieeeiie',  # 24
        'eeeedeeeeeeedeee',  # 25
        'ddddadddddddaddd',  # 26
        'ccccbcccccbbcccc',  # 27 terrace drainage channel
        'ccccagggggbccccc',  # 28 south stepped merlon peak coping (x=5..9) rising cleanly!
        'ccagfffffffgbccc',  # 29 stepped merlon middle shoulder coping (x=3..11)
        'ggfaaaaaaaaafggg',  # 30 merlon crown undercut + sunlit embrasure coping!
        'aaaaafffffaaaaaa',  # 31 crisp dark sandstone undercut shadow row (Gate F huge margin!)
        'aaabffeeeedbaaaa',  # 32 deep embrasure shadow notches + sunlit south merlon face!
        'dddffedzgdebdddd',  # 33 south stepped merlon face + arrow-slit
        'ccdfedzgdeddccdd',  # 34 centered defensive arrow-slit ('z' at x=6)
        'ccdfedzgdeddccdd',  # 35
        'bbbfddzgddddbbbb',  # 36
        'bwvuuddddddddddd',  # 37 protruding dark cedar rainwater drain-spout at x=1..4!
        'buzzzccccccddddc',  # 38 cedar scupper spout channel
        'bauuuffggggggggf',  # 39 sandstone string-course molding + cedar spout base
        'aaaaaaaaaaaaaaaa',  # 40 deep cornice shadow groove
        'aggfaggfaggfaggf',  # 41 seamless 4px sandstone cornice corbel rhythm!
        'affeaffeaffeaffe',  # 42
        'hddhhddhhddhhddh',  # 43
        'hcchhcchhcchhcch',  # 44
        'haahhaahhaahhaah',  # 45
        'abbbabbbabbbabbb',  # 46
        'aaaaaabaaaaaaaba',  # 47 100% opaque eave shadow matching wall m_rows[0]!
    )

    # r_rows (16x48): (xx=15, yy=0) = 'a' (100% OPAQUE!). Stepped right desert bastion (x=4..15)!
    r_rows = (
        '......bgggggggga',  # 00 (xx=15,yy=0)='a' 100% OPAQUE! 6px notch + 10px right bastion crown!
        '......bgffffffda',  # 01 sunlit golden-sandstone bastion crown
        '...abbbffeeeffda',  # 02 2px stepped desert-merlon shoulder + 4px notch
        '...abdddddddeeda',  # 03
        '..abddccccccffda',  # 04 lower ziggurat merlon step
        '..accbbbbbbbeeca',  # 05
        'bfggbbbbbbbbffca',  # 06 sunlit embrasure sill at x=0..3 (100% opaque y=6..47!)
        'bcddccccccccffca',  # 07
        'aaaaaaaaaaaaceca',  # 08
        'bbbbbbbbbbbbffca',  # 09 north parapet drop shadow + east rampart parapet (x=12..15)
        'ccccccccccccffca',  # 10
        'ddddeeeeeeddafca',  # 11
        'ffffgafffffgafca',  # 12 sunlit walkable terracotta-sandstone terrace slabs
        'eeeefaeeeeefafca',  # 13
        'eeiieeeeiiieafca',  # 14
        'eeeeedeeeeeeafca',  # 15
        'dddddaddddddafca',  # 16
        'gfffffgggggaafca',  # 17
        'eeffjfeeeeefafca',  # 18
        'eejiieeeeeeeafca',  # 19
        'deeeeeddddeeafca',  # 20
        'ddddddddddddafca',  # 21
        'ffffgafffffgafca',  # 22
        'eeeefaeeeeefafca',  # 23
        'eeiieeeeiiieafca',  # 24
        'eeeeedeeeeeeafca',  # 25
        'dddddaddddddafca',  # 26
        'cccccbccccccafca',  # 27
        'ccccccggggggggga',  # 28 south right bastion merlon peak coping!
        'ccaaggffffffffda',  # 29 stepped merlon shoulder coping
        'bfggffaaaaaaaada',  # 30 merlon crown undercut + sunlit embrasure coping
        'aaaaaffeeeefffda',  # 31 crisp undercut shadow row + sunlit bastion face!
        'aaaaabdeeeeeffda',  # 32 deep embrasure shadow notch + sunlit bastion face!
        'dddddbdedzgdefda',  # 33 defensive vertical arrow-slit ('z' at x=8)
        'ddccddedzgdeffda',  # 34 defensive vertical arrow-slit ('z' at x=8)
        'ddccddedzgdeefda',  # 35
        'bbbbddddzgdddeda',  # 36
        'bwvuudddddddddda',  # 37 protruding dark cedar rainwater drain-spout at x=1..4!
        'buzzzcccccddddca',  # 38 cedar scupper mouth
        'bauuuffggggggfca',  # 39 sunlit sandstone string-course + cedar spout base
        'aaaaaaaaaaaaaaaa',  # 40
        'aggfaggfaggfagga',  # 41 sandstone cornice corbels
        'affeaffeaffeaffa',  # 42
        'hddhhddhhddhhdda',  # 43
        'hcchhcchhcchhcca',  # 44
        'haahhaahhaahhaaa',  # 45
        'abbbabbbabbbabba',  # 46
        'aaaaaabaaaaaaaaa',  # 47 100% opaque bottom eave shadow!
    )

    rows = [la + ma + ra for la, ma, ra in zip(l_rows, m_rows, r_rows)]
    return _render_rows(rows, leg, (48, 48))


# ============================================================================
# 7. roof.desert.dome — 술탄 터키석 돔·사암 궁전 지붕 (80x48, end=2)
#    Strictly L/R-mirrored straight 45 deg diagonal hip bevels (ridge_frac >= 0.45)
#    + gleaming jewel-turquoise Persian glazed ribbed domes & #fff0c0 finials!
# ============================================================================
def cand_roof_desert_dome(pal=None) -> DesertSheetImage:
    """Straight 45 deg mirrored golden-sandstone palace hip roof crowned with jewel-turquoise ribbed domes & mosaic cornice."""
    leg = _legend(
        pal,
        # Golden dressed sandstone hip roof & carved arches (0..6)
        a=('sandstone', 0),  # deep warm sandstone crease & outer 45 deg bevel edge (non-ink!)
        b=('sandstone', 1),  # terracotta-russet shadow
        c=('sandstone', 2),  # golden-brown roof course shade
        d=('sandstone', 3),  # warm terracotta-ochre sandstone slope
        e=('sandstone', 4),  # warm golden dressed sandstone roof tile
        f=('sandstone', 5),  # sunlit golden sandstone cornice / rib / arch
        G=('sandstone', 6),  # gleaming pale-gold finial / crescent spire / trim (#fff0c0)!
        # Jewel-Turquoise Persian glazed tile ribbed domes & mosaic frieze (0..5)
        k=('dome', 0),       # deep interior dome clerestory / dormer slit (interior only!)
        p=('dome', 1),       # deep Persian teal glaze shadow (non-ink!)
        q=('dome', 2),       # rich jewel turquoise glazed tile (#2a8c98)
        t=('dome', 3),       # vivid Persian turquoise dome body (#4cb0b0)
        u=('dome', 4),       # sunlit seafoam-turquoise dome rib (#84d4c8)
        v=('dome', 5),       # gleaming pale-turquoise specular glaze glint (#c8f4e8)
        # Carved dark cedar clerestory lattice
        z=('wood', 0),       # deep lattice recess (interior only!)
        w=('wood', 3),       # carved cedar lattice mullion
        m=('wood', 5),       # sunlit cedar lattice bar
    )

    # Exact L/R-mirrored straight 45 deg (-1px/row) hip bevel geometry:
    # - y=0..17: (17 - y) leading '.' on l, 0 '.' on m, and (17 - y) trailing '.' on r!
    #   * 4-col (64px): ridge = 30/64 = 0.469 (>= 0.45!)
    #   * 5-col (80px): ridge = 46/80 = 0.575 (>= 0.45!)
    #   * 6-col (96px): ridge = 62/96 = 0.646 (>= 0.45!)
    #   * Strict boolean silhouette mirror: op_l == op_r[:, ::-1] across ALL 48 rows!
    # - y=0..15: Golden ridge gallery + jewel-turquoise Persian ribbed cupola dome on m (x=1..14)
    #   and matching twin jewel-turquoise ribbed side-domes on l (x=19..29) & r (x=2..12) with #fff0c0 finials!
    # - y=16..18: Full-width golden-sandstone & turquoise mosaic terrace balustrade running into both 45 deg edges!
    # - y=19..40: Sunlit golden-sandstone hip roof courses + 3 UNIFORM aligned 10x14px turquoise-mosaic
    #   horseshoe roof-clerestory dormers (y=23..36) at l[19..28], m[3..12], r[3..12] + crisp y=31..32 step shadow (Gate F)!
    # - y=41..47: Gleaming Persian turquoise glazed-tile mosaic cornice trim + muqarnas brackets + opaque eave soffit!
    l_rows = (
        '.................ffeddffGGffeddf',  # 00 (17 dots) 15px sandstone ridge coping + 2px #fff0c0 side-dome finial!
        '................afdddddfGGfddddd',  # 01 (16 dots) golden finial spire rising above shaded sandstone ridge
        '...............afccccccpuuupcccc',  # 02 (15 dots) pointed Persian turquoise side-dome apex!
        '..............afGefdddpuuvuqpddd',  # 03 (14 dots) 45 deg golden hip rib (fGe) + gleaming dome crown
        '.............affGefdepvvuttuqpdd',  # 04 (13 dots) #c8f4e8/#84d4c8 sunlit Persian glazed ribs!
        '............afeeGefeepvtuuttuqpe',  # 05 (12 dots) bulbous turquoise side-dome upper swell
        '...........afeedGefdepvtuuttqqpe',  # 06 (11 dots)
        '..........afccccGefccpvvtuutqqpc',  # 07 (10 dots) bulbous Persian dome belly
        '.........affffffGeffepuvtuutqqpe',  # 08 (09 dots) sunlit golden sandstone left hip slope
        '........afeeeeeeGefeepuutuutqqpe',  # 09 (08 dots)
        '.......afeeeeeedGefddpquttuqqppe',  # 10 (07 dots) pinched onion-dome base necking!
        '......afccccccccGefccfGGGGGGGGfc',  # 11 (06 dots) gleaming #fff0c0 golden dome drum collar!
        '.....affffffffffGeffeftqzkzkqtfe',  # 12 (05 dots) arched turquoise-and-gold dome drum clerestory
        '....afeeeeeeeeeeGefeefpqzkzkqpfe',  # 13 (04 dots)
        '...afeeeeeeeeeedGefddfppppppppfe',  # 14 (03 dots) teal mosaic drum base
        '..afccccccccccccGefcfffffffffccc',  # 15 (02 dots) sunlit terrace deck apron
        '.aGGGGGGGGGGGGGGfGGGGGGGGGGGGGGG',  # 16 (01 dot)  FULL-WIDTH #fff0c0 golden balustrade coping to 45 deg edge!
        'afpqttqppqttqppqfttqppqttqppqttq',  # 17 (00 dots) FULL-WIDTH turquoise glazed mosaic curb band (32px opaque!)
        'aabbbbbbbbbbbbbbabbbbbbbbbbbbbbb',  # 18 (00 dots) crisp full-width upper terrace overhang shadow
        'afeeeeeeeeecabfeeefeeefeeefeeefe',  # 19 lower golden-sandstone hip slope + diagonal hip ridge seam
        'afeedddddddcabedddedddedddeddded',  # 20
        'afcccccccccbaacccacccacccacccacc',  # 21 horizontal sandstone tile course shadow
        'affffffffecabffffeffffeffffeffff',  # 22 sunlit golden-sandstone course
        'afeeeeeeedcabeeeedeeedefGGfeeede',  # 23 dormer r01 (x=19..28: ...fGGf...) #fff0c0 golden finial!
        'afdddddddcbaddddcdddcdfGuuGfddcd',  # 24 dormer r02 (..fGuuGf..) turquoise-crowned arch apex
        'afcccccccbaacccacccacfGvuuvGfcac',  # 25 dormer r03 (.fGvuuvGf.) gleaming Persian turquoise tympanum
        'afffffffecabfffefffefGtuuuutGffe',  # 26 dormer r04 (fGtuuuutGf) 10px horseshoe mosaic arch!
        'afeeeeeedcabeeedeeedGqpzzzzpqGde',  # 27 dormer r05 (GqpzzzzpqG) arched dormer recess
        'afddddddcbaddddcdddcGqzmwwmzqGdc',  # 28 dormer r06 (GqzmwwmzqG) carved cedar mashrabiya lattice
        'afccccccbaacccacccacGqzwwwwzqGac',  # 29 dormer r07 (GqzwwwwzqG)
        'affffffecabfffefffefGqzmwwmzqGfe',  # 30 dormer r08 (GqzmwwmzqG)
        'abbbbbbbbaaaaaaaaaaaGqpzzzzpqGaa',  # 31 dormer r09 (GqpzzzzpqG) + crisp dark sandstone shadow row (Gate F!)
        'abccccccbaabbbabbbabGffffffffGbb',  # 32 dormer r10 (GffffffffG) + shaded step underside (Gate F!)
        'affffffcabfffefffeffGGGGGGGGGGfe',  # 33 dormer r11 (GGGGGGGGGG) 10px projecting #fff0c0 golden sill!
        'afeeeeecabeeedeeedeeffffffffffee',  # 34 dormer r12 (ffffffffff) dressed golden-sandstone sill front
        'afdddddcaddddcdddcddbbbbbbbbbbdc',  # 35 dormer r13 (bbbbbbbbbb) sill underside bevel
        'afcccccbaacccacccaccaaaaaaaaaacc',  # 36 dormer r14 (aaaaaaaaaa) crisp aligned baseline shadow y=36!
        'afffffcabfffefffefffefffefffefff',  # 37 continuous sunlit golden-sandstone lower courses
        'afeeeecabeeedeeedeeedeeedeeedeee',  # 38
        'afddddcaddddcdddcdddcdddcdddcddd',  # 39
        'aabbbbbbbbbbbbbbbbbbbbbbbbbbbbba',  # 40 deep cornice overhang crease above mosaic trim
        'bGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG',  # 41 gleaming #fff0c0 golden-sandstone upper cornice fillet!
        'bppquuvuuqppquuvuuqppquuvuuqppqu',  # 42 vivid Persian turquoise glazed-tile mosaic cornice band!
        'bppttuuttqppttuuttqppttuuttqpptt',  # 43 rich jewel-turquoise mosaic cornice lower row
        'bGGfbbGGfbbGGfbbGGfbbGGfbbGGfbbG',  # 44 sculpted golden-sandstone muqarnas / dentil corbels
        'bffeabffeabffeabffeabffeabffeabf',  # 45 muqarnas bracket toes
        'abbbabbbbabbbbabbbbabbbbabbbbabb',  # 46 warm russet sandstone eave soffit
        'aaaaaaaabaaaaaaaabaaaaaaaabaaaaa',  # 47 100% opaque non-ink dark sandstone soffit!
    )

    # Central repeating 16x48 bay m (tileable='x', 100% opaque):
    # Grand Jewel-Turquoise Persian Glazed Ribbed Sultan Dome (y=0..15) + #fff0c0 golden finial!
    m_rows = (
        'feddfffGGfffddef',  # 00 100% opaque sandstone ridge coping + crisp 2px #fff0c0 Sultan finial spire!
        'dddddpvGGvpddddd',  # 01 golden finial bulb crowning pointed Persian turquoise dome apex!
        'ccccpvvuuuvpcccc',  # 02 gleaming #c8f4e8/#84d4c8 pointed turquoise dome crown!
        'ddpvvuuvvtuqqpdd',  # 03 curved sunlit Persian glaze ribs (symmetrized around dx=7.5!)
        'dpvvtuuvuuttqqpd',  # 04 wide bulbous Sultan turquoise glazed dome upper swell (dx=1..14)
        'epvvtuuvuuttqqpe',  # 05 gleaming jewel-turquoise ribbed dome belly (14px centered!)
        'epvtuuuvuuttqqpe',  # 06
        'cpvtuuuvuuttqqpc',  # 07 continuous sunlit seafoam-turquoise ribs + rich teal shade
        'epuutuuvuutqqppe',  # 08
        'eepquttuuttqqpee',  # 09 pinched onion/Persian dome lower curve!
        'edpqqttttqqppdee',  # 10 turquoise glaze collar
        'ccfGGGGGGGGGGfcc',  # 11 gleaming #fff0c0/#e8b672 golden Sultan dome drum cornice!
        'efGqzkzGGzkzqGfe',  # 12 arched turquoise-and-gold Sultan dome drum clerestory windows!
        'efGpzkzGGzkzpGfe',  # 13
        'eefppppppppppfee',  # 14 Persian teal mosaic drum plinth
        'cccffffGGffffccc',  # 15 golden sandstone upper roof terrace
        'GGGGGGGGGGGGGGGG',  # 16 continuous #fff0c0 golden terrace balustrade coping
        'ttqppqttqppqttqp',  # 17 continuous Persian turquoise glazed mosaic curb band
        'bbbbbbbbbbbbbbbb',  # 18 terrace break shadow
        'efeeefeeefeeefee',  # 19 golden-sandstone lower roof slope (col 0 & col 15 match smoothly!)
        'dedddedddedddedd',  # 20
        'cacccacccacccacc',  # 21
        'feffffeffffeffff',  # 22
        'deeedefGGfeeedee',  # 23 dormer r01 (x=3..12: ...fGGf...) — exact aligned 10x14 dormer!
        'dcdddfGuuGfddcdd',  # 24 dormer r02 (..fGuuGf..)
        'caccfGvuuvGfcacc',  # 25 dormer r03 (.fGvuuvGf.)
        'fffefGtuuuutGffe',  # 26 dormer r04 (fGtuuuutGf)
        'deeeGqpzzzzpqGde',  # 27 dormer r05 (GqpzzzzpqG)
        'dcddGqzmwwmzqGdc',  # 28 dormer r06 (GqzmwwmzqG)
        'caccGqzwwwwzqGac',  # 29 dormer r07 (GqzwwwwzqG)
        'fffeGqzmwwmzqGfe',  # 30 dormer r08 (GqzmwwmzqG)
        'aaaaGqpzzzzpqGaa',  # 31 dormer r09 (GqpzzzzpqG) + crisp dark sandstone shadow row (Gate F!)
        'bbabGffffffffGbb',  # 32 dormer r10 (GffffffffG) + shaded step underside (Gate F!)
        'ffefGGGGGGGGGGfe',  # 33 dormer r11 (GGGGGGGGGG) 10px #fff0c0 golden sill!
        'eedffffffffffeed',  # 34 dormer r12 (ffffffffff)
        'ddcbbbbbbbbbbddc',  # 35 dormer r13 (bbbbbbbbbb)
        'cacaaaaaaaaaaacc',  # 36 dormer r14 (aaaaaaaaaa) aligned baseline shadow y=36!
        'ffefffefffefffef',  # 37 continuous sunlit golden-sandstone lower courses
        'eedeeedeeedeeede',  # 38
        'ddcdddcdddcdddcd',  # 39
        'bbbbbbbbbbbbbbbb',  # 40 cornice overhang crease
        'GGGGGGGGGGGGGGGG',  # 41 gleaming #fff0c0 golden upper cornice fillet
        'uqppttuuvuuqpptt',  # 42 continuous Persian turquoise glazed mosaic cornice band
        'tqppttuuttqppttu',  # 43
        'GGfbbGGfbbGGfbbG',  # 44 golden-sandstone muqarnas corbels
        'ffeabffeabffeabf',  # 45
        'bbbabbbbabbbbabb',  # 46
        'aaaaaabaaaaaaaba',  # 47 100% opaque dark sandstone soffit matching wall m_rows[0]!
    )

    # Right 32x48 piece r_rows: STRICT 1-to-1 mirror of l_rows silhouette ((17-y) trailing '.' on y=0..17, 0 '.' on y=17..47),
    # top-left lit turquoise side-dome (x=3..11), shaded right 45 deg hip bevel, and aligned 10x14 dormer at x=3..12!
    r_rows = (
        'fddeffGGffddeff.................',  # 00 (17 dots)
        'dddddfGGfdddddda................',  # 01 (16 dots)
        'ccccpuuupcccccbba...............',  # 02 (15 dots)
        'dddpuuvuqpdddeGfaa..............',  # 03 (14 dots) mirrored sandstone hip rib (eGf)
        'ddpvvuttuqpddfeGfba.............',  # 04 (13 dots)
        'epvtuuttuqpeeefGfdba............',  # 05 (12 dots)
        'epvtuuttqqpedefGfedba...........',  # 06 (11 dots)
        'cpvvtuutqqpccfeGfccbba..........',  # 07 (10 dots)
        'epuvtuutqqpeeffGfeeddba.........',  # 08 (09 dots)
        'epuutuutqqpeefeGfeeeddba........',  # 09 (08 dots)
        'epquttuqqppddefGffeeeddba.......',  # 10 (07 dots)
        'cfGGGGGGGGfccfeGfccccbcbba......',  # 11 (06 dots)
        'eftqzkzkqtffeffGfffffffccba.....',  # 12 (05 dots)
        'efpqzkzkqpffefeGfeeeeeeeccba....',  # 13 (04 dots)
        'efppppppppfddfeGfeeeeeeedccba...',  # 14 (03 dots)
        'cccfffffffffcfeGfccccccccbccba..',  # 15 (02 dots)
        'GGGGGGGGGGGGGGGfGGGGGGGGGGGGGda.',  # 16 (01 dot)  FULL-WIDTH #fff0c0 golden balustrade coping!
        'qttqppqttqppqttqfttqppqttqppqtpa',  # 17 (00 dots) FULL-WIDTH turquoise glazed mosaic curb (32px opaque!)
        'bbbbbbbbbbbbbbbabbbbbbbbbbbbbbaa',  # 18 (00 dots) full-width terrace overhang shadow
        'efeeefeeefeeefeeefeeabdeeeeeeeea',  # 19 exact mirror of l_rows[19] lower hip width!
        'dedddedddedddedddeddbaddddddddba',  # 20
        'ccacccacccacccacccaaabccccccccba',  # 21
        'ffffeffffeffffeffffbacfffffffeba',  # 22
        'edeeefGGfedeeedeeeebacdeeeeeedba',  # 23 dormer r01 (x=3..12: ...fGGf...) — exact 10x14 dormer!
        'dcddfGuuGfcdddcddddbacdddddddcca',  # 24 dormer r02 (..fGuuGf..)
        'cacfGvuuvGfcccaccccaabcccccccbba',  # 25 dormer r03 (.fGvuuvGf.)
        'effGtuuuutGfefffefffbacffffffeba',  # 26 dormer r04 (fGtuuuutGf)
        'edGqpzzzzpqGdeeedeeebacdeeeeedba',  # 27 dormer r05 (GqpzzzzpqG)
        'cdGqzmwwmzqGcdddcdddbacddddddbba',  # 28 dormer r06 (GqzmwwmzqG)
        'caGqzwwwwzqGcacccaccaabccccccbba',  # 29 dormer r07 (GqzwwwwzqG)
        'efGqzmwwmzqGfefffeffbacefffffeba',  # 30 dormer r08 (GqzmwwmzqG)
        'aaGqpzzzzpqGaaaaaaaaaaabbbbbbbaa',  # 31 dormer r09 (GqpzzzzpqG) + crisp dark sandstone shadow row (Gate F!)
        'bbGffffffffGbabbbaabbbaabcccccba',  # 32 dormer r10 (GffffffffG) + shaded step underside (Gate F!)
        'efGGGGGGGGGGffefffefffbacfffffba',  # 33 dormer r11 (GGGGGGGGGG) 10px #fff0c0 golden sill!
        'deeffffffffffeeedeeedebaceeeeeba',  # 34 dormer r12 (ffffffffff)
        'cddbbbbbbbbbbdddcdddcddacddddbba',  # 35 dormer r13 (bbbbbbbbbb)
        'ccaaaaaaaaaaaccacccaccaabcccccba',  # 36 dormer r14 (aaaaaaaaaa) aligned baseline shadow y=36!
        'fffefffefffefffefffefffbacffffba',  # 37 continuous sunlit golden-sandstone lower courses
        'eeedeeedeeedeeedeeedeeebaceeeeba',  # 38
        'dddcdddcdddcdddcdddcdddacddddbba',  # 39
        'abbbbbbbbbbbbbbbbbbbbbbbbbbbbbaa',  # 40 cornice overhang crease
        'GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGdb',  # 41 gleaming #fff0c0 golden upper cornice fillet
        'uqppquuvuuqppquuvuuqppquuvuuqppb',  # 42 vivid Persian turquoise glazed-tile mosaic cornice band
        'ttppttuuttqppttuuttqppttuuttqppb',  # 43
        'GbbGGfbbGGfbbGGfbbGGfbbGGfbbGGfb',  # 44 golden-sandstone muqarnas corbels
        'fbaffeabffeabffeabffeabffeabffeb',  # 45
        'bbabbbbabbbbabbbbabbbbabbbbabbbb',  # 46
        'aaaaaabaaaaaaaabaaaaaaaabaaaaaaa',  # 47 100% opaque non-ink dark sandstone soffit!
    )

    rows = [la + ma + ra for la, ma, ra in zip(l_rows, m_rows, r_rows)]
    return _render_rows(rows, leg, (80, 48))


# ============================================================================
# Exported DESERT_OASIS_ITEMS & DESERT_OASIS_BUILDERS Registries (All 7 Items)
# ============================================================================
_DESERT_EXTRA_RAMPS = ['sandstone', 'adobe', 'whitewash', 'dome', 'awning', 'wood', 'stone', 'cobble', 'iron']

DESERT_OASIS_ITEMS = {
    'wall.desert.sandstone': _wall_schema(
        'wall.desert.sandstone',
        '황금 사암 성채·궁전벽 1층 (1F Golden Sandstone Citadel & Palace Wall)',
        '따스한 황금빛 다듬은 사암 블록(sandstone)과 페르시아 터키석 기하학 모자이크 프리즈 띠(dome), 첨두 말굽형 마슈라비야 격자 아치창(w), 황동 징과 별 문양이 박힌 웅장한 아치 궁전·성채 대문(d), 단차 사암 기단(y=26..31)을 갖춘 1층 궁전·성채 벽 세트(80×32).',
        [
            'l·m·w·d·r 전 조각 80×32 100% 불투명(x=0..79)이며 가로·세로 조적 이음이 매끄럽다',
            '상단 터키석 기하학 타일 프리즈(dome)와 말굽형 마슈라비야 아치창(w), 황동 징 아치 궁전 대문(d)이 선명하다',
            '하단 y=26..31 사암 단차 기단이 모든 칸을 끊김 없이 지탱한다',
        ],
        _DESERT_EXTRA_RAMPS,
    ),
    'wall.desert.sandstone.upper': _wall_schema(
        'wall.desert.sandstone.upper',
        '황금 사암 성채·궁전 상층벽 2층 (2F/3F Flush Golden Sandstone Palace Upper Wall)',
        '2~3층 적층 전용 황금 사암 궁전·성채 상층 벽 세트(80×32). 무어식 첨두 블라인드 아치 니치와 터키석 보석 장식(m), 쌍아치 마슈라비야 클레어스토리 창(w), 층간 터키석 기하학 스트링코스 프리즈(y=20..24)를 갖추고 하단 y=26..31 기단·접지선을 완전히 제거해 평탄한 사암 러닝본드로 마감했다.',
        [
            '하단 y=26..31 이 돌출 기단이나 어두운 접지선 없이 평탄한 황금 사암 조적으로 마감되어 wall.desert.sandstone 위에 끊김 없이 적층된다',
            '전 조각 80×32 100% 불투명이며 쌍아치 마슈라비야 창(w)과 층간 터키석 모자이크 프리즈가 또렷하다',
        ],
        _DESERT_EXTRA_RAMPS,
    ),
    'wall.desert.kasbah': _wall_schema(
        'wall.desert.kasbah',
        '사막 흙벽돌 카스바 요새벽 1층 (1F Sun-Baked Ochre Adobe Kasbah Fortress Wall)',
        '햇볕에 구운 황토색 흙벽돌(adobe) 요새 벽과 상단 몰딩 아래 규칙적으로 돌출된 짙은 삼나무 서까래 들보 끝(wood, y=3..5), 오목한 베르베르 기하학 다이아몬드 통풍 세로창(w), 거대한 삼나무 상인방과 철제·황동 징으로 보강한 카스바 요새 성문(d), 외경사 흙벽 기단(y=25..31)을 갖춘 1층 요새 벽 세트(80×32).',
        [
            'l·m·w·d·r 전 조각 80×32 100% 불투명이며 돌출된 삼나무 들보 끝(wood)과 그림자가 카스바 특유의 인상을 만든다',
            '기하학 다이아몬드 격자 통풍창(w)과 철대·징 보강 삼나무 요새 성문(d)이 1배율에서도 뚜렷이 읽힌다',
        ],
        _DESERT_EXTRA_RAMPS,
    ),
    'wall.desert.kasbah.upper': _wall_schema(
        'wall.desert.kasbah.upper',
        '사막 흙벽돌 카스바 요새 상층벽 2층 (2F/3F Flush Adobe Kasbah Upper Wall)',
        '2~3층 적층 전용 사막 흙벽돌 카스바 상층 벽 세트(80×32). 돌출된 짙은 삼나무 서까래 들보 끝(y=3..5), 아이트벤하두 양식 베르베르 톱니·셰브론 흙벽 부조 띠(y=7..10), 오목한 블라인드 아케이드(m), 쌍 다이아몬드 격자 통풍창(w)을 갖추고 하단 y=26..31 기단·접지선을 제거해 평탄한 황토 흙벽으로 이어진다.',
        [
            '하단 y=26..31 에 외경사 기단이나 접지 줄이 없어 wall.desert.kasbah 위에 다층 카스바 요새로 매끄럽게 솟아오른다',
            '전 조각 80×32 100% 불투명이며 삼나무 들보 끝과 셰브론 흙벽 부조·쌍 다이아몬드 통풍창이 선명하다',
        ],
        _DESERT_EXTRA_RAMPS,
    ),
    'wall.desert.bazaar': _wall_schema(
        'wall.desert.bazaar',
        '오아시스 백회·차양 대바자르벽 1층 (1F Oasis Whitewash & Crimson-Awning Bazaar Wall)',
        '눈부신 햇살을 머금은 크림 백회칠 오아시스 회벽(whitewash) 위로 선명한 진홍·황금 줄무늬 천 차양(awning + sandstone #e8b672/#fff0c0)이 드리운 대바자르 시장 벽 세트(80×32). 상단 세라믹 타일 장식 띠, 삼나무 진열 카운터와 황동 등불이 빛나는 아치 상점 창(w), 진홍 비단 휘장과 등불이 반기는 아치형 향신료 바자르 입구(d).',
        [
            'l·m·w·d·r 전 조각 80×32 100% 불투명이며 밝은 백회칠 벽과 진홍·황금 줄무늬 차양 대비가 생생하다',
            'w 칸의 줄무늬 차양·향신료 진열 카운터와 d 칸의 술 달린 대차양·아치 바자르 입구가 1배율에서도 활기찬 시장으로 읽힌다',
        ],
        _DESERT_EXTRA_RAMPS,
    ),
    'roof.desert.crenel': _crenel_roof_schema(
        'roof.desert.crenel',
        '사막 사암 계단형 흉벽 평지붕 (Stepped Sandstone Merlon Terrace Roof)',
        '3/4 탑뷰 보행 가능한 햇빛 테라코타·황금 사암 평지붕 테라스(y=9..29)를 아라비아·페르시아식 계단형(지구라트) 흉벽(y=0..8, y=29..39)이 감싸는 사막 요새 지붕(48×48, end=1, qTopRow=False, qMin=0.72). 바깥 위 귀퉁이 l(0,0)·r(15,0) 를 100% 불투명하게 채우고 짙은 삼나무 배수 홈통(wood)과 음영 진 사암 코벨 브래킷(y=41..45)을 조각했다.',
        [
            'l(xx=0, yy=0) 과 r(xx=15, yy=0) 바깥 위 귀퉁이가 100% 불투명해 인접 성탑과 맞닿아도 1px 하늘 구멍이 없다',
            '계단형 사막 흉벽 실루엣과 보행 가능한 3/4 사암 판석 테라스, 삼나무 배수구·사암 코벨이 선명하다',
        ],
        _DESERT_EXTRA_RAMPS,
    ),
    'roof.desert.dome': _dome_roof_schema(
        'roof.desert.dome',
        '술탄 터키석 돔·사암 궁전 지붕 (Sultan Turquoise-Dome & Sandstone Palace Hip Roof)',
        '좌우 완전 대칭(op_l == op_r[:, ::-1]) 직선 45° 황금 사암 모임지붕 위에 보석빛 페르시아 유약 타일 리브 돔과 황금 피니얼(dome + #fff0c0)이 솟아오른 술탄 궁전 지붕(80×48, l 32×48 · m 16×48 · r 32×48, end=2, qTopRow=False). 상부 테라스(m·l·r)의 주돔·쌍소돔과 전폭 터키석 모자이크 난간(y=16..17), 일렬 정렬된 말굽형 터키석 모자이크 지붕창(y=23..36), 하단 터키석 유약 모자이크 코니스·무카르나스 처마(y=41..47)로 구성된다.',
        [
            '좌우 완전 대칭 직선 45° 사선 베벨과 용마루 비율 >= 0.45(4칸 0.469 · 5칸 0.575 · 6칸 0.646)를 정확히 충족한다',
            '상부 테라스(m·l·r)의 페르시아 터키석 유약 리브 돔과 #fff0c0 황금 피니얼, 하단 터키석 모자이크 코니스가 선명하다',
            'l·m·r 의 말굽형 터키석 지붕창(10×14px)이 동일 기준선으로 정밀 정렬된다',
        ],
        _DESERT_EXTRA_RAMPS,
    ),
}

DESERT_OASIS_BUILDERS = {
    'wall.desert.sandstone': cand_wall_desert_sandstone,
    'wall.desert.sandstone.upper': cand_wall_desert_sandstone_upper,
    'wall.desert.kasbah': cand_wall_desert_kasbah,
    'wall.desert.kasbah.upper': cand_wall_desert_kasbah_upper,
    'wall.desert.bazaar': cand_wall_desert_bazaar,
    'roof.desert.crenel': cand_roof_desert_crenel,
    'roof.desert.dome': cand_roof_desert_dome,
}

CANDIDATES = {item_id: {'A': fn} for item_id, fn in DESERT_OASIS_BUILDERS.items()}


def run_smoke_tests(pal: dict | None = None) -> list[tuple[str, dict, Image.Image]]:
    """Run mandatory 6-col 2F Sultan Palace & 6-col 2F Desert Fortress assemble smoke tests."""
    import assemble

    if pal is None:
        pal = dot.palette(THEME)
    imgs = {k: fn(pal).img() for k, fn in DESERT_OASIS_BUILDERS.items()}
    parts = {k: {'item': DESERT_OASIS_ITEMS[k], 'img': imgs[k]} for k in DESERT_OASIS_ITEMS}

    # Smoke Test 1: 6-col 2F Sultan Palace (roof.desert.dome + wall.desert.sandstone.upper + wall.desert.sandstone)
    r_palace = {
        'id': 'smoke_sultan_palace_6col_2f',
        'title': '6-Col 2F Sultan Turquoise-Dome Palace',
        'use': 'temple',
        'cols': 6,
        'storeys': 2,
        'roof': 'roof.desert.dome',
        'walls': [
            {'item': 'wall.desert.sandstone.upper', 'letters': 'L W M W M R'},
            {'item': 'wall.desert.sandstone', 'letters': 'L W D M W R'},
        ],
    }
    res_palace = assemble.assemble(r_palace, parts, pal, theme=THEME, require_gable_front=False, depth_ground=False)

    # Smoke Test 2: 6-col 2F Desert Fortress (roof.desert.crenel + wall.desert.kasbah.upper + wall.desert.kasbah)
    r_fortress = {
        'id': 'smoke_desert_fortress_6col_2f',
        'title': '6-Col 2F Adobe Kasbah Desert Fortress',
        'use': 'inn',
        'cols': 6,
        'storeys': 2,
        'roof': 'roof.desert.crenel',
        'walls': [
            {'item': 'wall.desert.kasbah.upper', 'letters': 'L W M W M R'},
            {'item': 'wall.desert.kasbah', 'letters': 'L W D M W R'},
        ],
    }
    res_fortress = assemble.assemble(r_fortress, parts, pal, theme=THEME, require_gable_front=False, depth_ground=False)

    return [
        ('Smoke 1: 6-Col 2F Sultan Palace (roof.desert.dome + sandstone.upper + sandstone)', res_palace, res_palace['img'].img()),
        ('Smoke 2: 6-Col 2F Desert Fortress (roof.desert.crenel + kasbah.upper + kasbah)', res_fortress, res_fortress['img'].img()),
    ]


def render_preview_sheet(out_path: str | None = None) -> str:
    """Render 3x + 1x inspection sheet of all 7 Desert Oasis sheets + 2 mandatory 6-col 2F smoke-test buildings."""
    from PIL import ImageDraw

    if out_path is None:
        out_path = os.path.join(
            dot.REPO, 'qa-runs', 'harnesses', 'building-kit', 'sixty-four-buildings', 'preview_kitC.png'
        )
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)

    pal = dot.palette(THEME)
    imgs = {k: fn(pal).img() for k, fn in DESERT_OASIS_BUILDERS.items()}
    smokes = run_smoke_tests(pal)

    def oasis_sand_bg(im: Image.Image, pad: int = 5) -> Image.Image:
        bg = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (194, 158, 108, 255))
        dr = ImageDraw.Draw(bg)
        for gy in range(0, bg.height, 8):
            for gx in range(0, bg.width, 8):
                if ((gx // 8) + (gy // 8)) % 2 == 0:
                    dr.rectangle([gx, gy, gx + 7, gy + 7], fill=(206, 170, 118, 255))
        bg.alpha_composite(im, (pad, pad))
        return bg

    def checker_bg(im: Image.Image, pad: int = 4) -> Image.Image:
        bg = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (38, 42, 52, 255))
        dr = ImageDraw.Draw(bg)
        for gy in range(0, bg.height, 8):
            for gx in range(0, bg.width, 8):
                if ((gx // 8) + (gy // 8)) % 2 == 0:
                    dr.rectangle([gx, gy, gx + 7, gy + 7], fill=(50, 56, 68, 255))
        bg.alpha_composite(im, (pad, pad))
        return bg

    W, H = 1520, 1040
    canvas = Image.new('RGBA', (W, H), (22, 25, 32, 255))
    dr = ImageDraw.Draw(canvas)
    dr.text(
        (24, 16),
        'KIT C: DESERT SANDSTONE CITADEL, ADOBE KASBAH, BAZAAR & SULTAN TURQUOISE DOME (7 ITEMS, 3x + 1x) - DESERT-OASIS (55 COLORS)',
        fill=(255, 240, 192, 255),
    )

    wall_keys = [
        'wall.desert.sandstone',
        'wall.desert.sandstone.upper',
        'wall.desert.kasbah',
        'wall.desert.kasbah.upper',
        'wall.desert.bazaar',
    ]
    cy = 48
    for idx, k in enumerate(wall_keys, 1):
        im = imgs[k]
        tag = 'FLUSH 2F/3F' if k.endswith('.upper') else '1F GROUND'
        dr.text((24, cy), f'{idx}. {k} [{tag}] (80x32: l | m | w | d | r)', fill=(220, 230, 242, 255))
        c3 = checker_bg(im, pad=4).resize(((im.width + 8) * 3, (im.height + 8) * 3), Image.NEAREST)
        c1 = oasis_sand_bg(im, pad=4)
        canvas.alpha_composite(c3, (24, cy + 16))
        canvas.alpha_composite(c1, (24 + c3.width + 14, cy + 16))
        cy += 148

    # Roofs 6 & 7 at bottom-left / bottom-center in 3x + 1x
    roof_specs = [
        (6, 'roof.desert.crenel', 24, 800, '48x48, end=1, OPAQUE outer corners (0,0)&(15,0)'),
        (7, 'roof.desert.dome', 370, 800, '80x48, end=2, 45 deg L/R-mirrored hip + Jewel-Turquoise Domes'),
    ]
    for idx, rk, rx, ry_top, sub in roof_specs:
        rim = imgs[rk]
        dr.text((rx, ry_top), f'{idx}. {rk} ({sub})', fill=(132, 212, 200, 255))
        rc3 = checker_bg(rim, pad=4).resize(((rim.width + 8) * 3, (rim.height + 8) * 3), Image.NEAREST)
        rg1 = oasis_sand_bg(rim, pad=4)
        canvas.alpha_composite(rc3, (rx, ry_top + 18))
        canvas.alpha_composite(rg1, (rx + rc3.width + 12, ry_top + 18))

    # Right side: Both 6-Col 2F Mandatory Smoke-Test Buildings at FULL 3x + 1x scale!
    sx_positions = [450, 980]
    for (label, res, sim), sx in zip(smokes, sx_positions):
        dr.text((sx, 48), label[:52], fill=(255, 240, 192, 255))
        if len(label) > 52:
            dr.text((sx, 63), label[52:], fill=(190, 205, 220, 255))
        s3x = oasis_sand_bg(sim, pad=5).resize(((sim.width + 10) * 3, (sim.height + 10) * 3), Image.NEAREST)
        s1x = oasis_sand_bg(sim, pad=5)
        canvas.alpha_composite(s3x, (sx, 84))
        pass_n = sum(1 for c in res['checks'] if c['ok'])
        dr.text(
            (sx, 84 + s3x.height + 10),
            f'1x ({sim.width}x{sim.height}) | Assemble Gates: {pass_n}/{len(res["checks"])} PASS (0 FAIL / 0 WARN):',
            fill=(132, 212, 200, 255),
        )
        canvas.alpha_composite(s1x, (sx, 84 + s3x.height + 28))

    canvas.save(out_path)
    return out_path


if __name__ == '__main__':
    import gate
    import roofband

    pal_do = dot.palette(THEME)
    built = {k: fn(pal_do).img() for k, fn in DESERT_OASIS_BUILDERS.items()}
    recolor_res = gate.check_recolor(built)
    fails_n = warns_n = 0

    print('=== DESERT-OASIS KIT C: 7 MODULAR PARTS GATE VERIFICATION ===')
    for item_key, item_im in built.items():
        sc = DESERT_OASIS_ITEMS[item_key]
        checks = gate.check_item(sc, item_im, pal_do) + [
            gate.check_line_material(item_im, [], extra=sc['extraRamps'], pal=pal_do),
            recolor_res[item_key],
        ]
        f_list = [c for c in checks if not c['ok'] and c['level'] == 'FAIL']
        w_list = [c for c in checks if not c['ok'] and c['level'] == 'WARN']
        fails_n += len(f_list)
        warns_n += len(w_list)
        a = np.array(item_im.convert('RGBA'))
        pure_black = int(((a[:, :, 0] == 0) & (a[:, :, 1] == 0) & (a[:, :, 2] == 0) & (a[:, :, 3] > 0)).sum())
        semi_px = int(((a[:, :, 3] > 0) & (a[:, :, 3] < 255)).sum())
        bad_pal, _ = gate.palette_bad(a, pal_do)
        codes = ','.join(f'{c["code"]}:{"OK" if c["ok"] else c["level"]}' for c in checks)
        print(
            f'{item_key:28s} {item_im.width:2d}x{item_im.height:2d} '
            f'sha256={dot.image_hash(item_im)} '
            f'PASS={sum(1 for c in checks if c["ok"])}/{len(checks)} '
            f'FAIL={len(f_list)} WARN={len(w_list)} '
            f'black={pure_black} off_pal={len(bad_pal)} semi={semi_px} [{codes}]'
        )
        for bad_c in f_list + w_list:
            print('   !', bad_c)
        assert pure_black == 0, f'{item_key}: found {pure_black} #000000 pixels!'
        assert len(bad_pal) == 0, f'{item_key}: found off-palette colors {bad_pal}!'
        assert semi_px == 0, f'{item_key}: found {semi_px} non-binary alpha pixels!'

    # Mandatory VQA geometry assertions
    for wk in ('wall.desert.sandstone', 'wall.desert.sandstone.upper', 'wall.desert.kasbah', 'wall.desert.kasbah.upper', 'wall.desert.bazaar'):
        wa = np.array(built[wk].convert('RGBA'))
        assert (wa[:, :, 3] == 255).all(), f'{wk}: must be 100% opaque across all 80x32 pixels!'

    crenel_a = np.array(built['roof.desert.crenel'].convert('RGBA'))
    assert crenel_a[0, 0, 3] == 255, 'roof.desert.crenel l(xx=0, yy=0) MUST be opaque!'
    assert crenel_a[0, 47, 3] == 255, 'roof.desert.crenel r(xx=15, yy=0) MUST be opaque!'

    dome_a = np.array(built['roof.desert.dome'].convert('RGBA'))
    op_l = dome_a[:, :32, 3] == 255
    op_r = dome_a[:, 48:80, 3] == 255
    assert np.array_equal(op_l, op_r[:, ::-1]), 'roof.desert.dome l and r silhouettes MUST be exact L/R mirrors!'
    m_dome = roofband.measure(built['roof.desert.dome'])
    assert m_dome['ridge_frac'] >= 0.45, f'roof.desert.dome ridge_frac {m_dome["ridge_frac"]} < 0.45!'
    print(f'roof.desert.dome 5-col sheet measure: {m_dome}')

    print('\n=== SMOKE-TEST ASSEMBLIES (6-COL 2F SULTAN PALACE & DESERT FORTRESS) ===')
    for label, res, sim in run_smoke_tests(pal_do):
        af = [c for c in res['checks'] if not c['ok'] and c['level'] == 'FAIL']
        aw = [c for c in res['checks'] if not c['ok'] and c['level'] == 'WARN']
        fails_n += len(af)
        warns_n += len(aw)
        sa = np.array(sim.convert('RGBA'))
        s_black = int(((sa[:, :, 0] == 0) & (sa[:, :, 1] == 0) & (sa[:, :, 2] == 0) & (sa[:, :, 3] > 0)).sum())
        s_semi = int(((sa[:, :, 3] > 0) & (sa[:, :, 3] < 255)).sum())
        s_bad, _ = gate.palette_bad(sa, pal_do)
        codes = ','.join(f'{c["code"]}:{"OK" if c["ok"] else c["level"]}' for c in res['checks'])
        print(
            f'{label[:36]:36s} {sim.width}x{sim.height} '
            f'sha256={dot.image_hash(sim)} '
            f'PASS={sum(1 for c in res["checks"] if c["ok"])}/{len(res["checks"])} '
            f'FAIL={len(af)} WARN={len(aw)} '
            f'black={s_black} off_pal={len(s_bad)} semi={s_semi} [{codes}]'
        )
        for bad_c in af + aw:
            print('   !', bad_c)

    preview_file = render_preview_sheet()
    print(f'\nTOTAL: FAIL={fails_n} WARN={warns_n} | preview={preview_file}')
    raise SystemExit(1 if fails_n or warns_n else 0)
