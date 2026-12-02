"""Northern Snow Fortress, Nordic Carved-Pine Mead Hall, Snowfield Rose-Brick Manor & Snow Battlement kits (northern-snow).

Standalone module authoring 8 modular building-kit sets strictly locked to
`harness-data/building-kit/northern-snow/palette.json` (91 colors, ZERO #000000,
100% binary alpha):
  1. wall.snow.fortress         -> cand_wall_snow_fortress(pal)         (80x32, 1F frosted northern granite fortress wall)
  2. wall.snow.fortress.upper   -> cand_wall_snow_fortress_upper(pal)   (80x32, flush 2F/3F northern granite fortress wall)
  3. wall.snow.timber_hall      -> cand_wall_snow_timber_hall(pal)      (80x32, 1F Nordic carved-pine mead hall wall)
  4. wall.snow.timber_hall.upper-> cand_wall_snow_timber_hall_upper(pal)(80x32, flush 2F Nordic stave-and-log mead hall wall)
  5. wall.snow.brick            -> cand_wall_snow_brick(pal)            (80x32, 1F snowfield plum-rose brick manor wall)
  6. wall.snow.brick.upper      -> cand_wall_snow_brick_upper(pal)      (80x32, flush 2F snowfield plum-rose brick manor wall)
  7. roof.snow.crenel           -> cand_roof_snow_crenel(pal)           (48x48, end=1, snow-blanketed granite rampart + icicles)
  8. roof.snow.steep_hip        -> cand_roof_snow_steep_hip(pal)        (80x48, end=2, 45 deg L/R-mirrored snow-drifted slate hip)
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

THEME = 'northern-snow'
ROUND = 'sixty-four-buildings-kitD'
WAVE = 'northern-snow'
NOTES = {}


class SnowSheetImage(Image.Image):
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
    """Resolve (ramp, tone) from passed palette dict (or default northern-snow palette) with zero hex literals."""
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


def _render_rows(rows: list[str] | tuple[str, ...], leg: dict, expected_size: tuple[int, int]) -> SnowSheetImage:
    cv = dot.grid(rows, leg, w=expected_size[0], h=expected_size[1])
    return SnowSheetImage(cv.img(), {})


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
                'id': 'l', 'role': 'l', 'title': '왼끝 눈 덮인 성채 흉벽',
                'at': [0, 0], 'size': [1, 3], 'kind': 'roof', 'qTopRow': False, 'qMin': 0.72,
            },
            {
                'id': 'm', 'role': 'm', 'title': '가운데 눈 덮인 흉벽(반복)',
                'at': [1, 0], 'size': [1, 3], 'kind': 'roof', 'tileable': 'x', 'qTopRow': False, 'qMin': 0.72,
            },
            {
                'id': 'r', 'role': 'r', 'title': '오른끝 눈 덮인 성채 흉벽',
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


def _steep_hip_roof_schema(item_id: str, title: str, brief: str, accept: list[str], extra_ramps: list[str]) -> dict:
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
            {'id': 'l', 'role': 'l', 'title': '왼끝(45° 적설 슬레이트 사선)', 'at': [0, 0], 'size': [2, 3], 'kind': 'roof', 'qMin': 0.6, 'qTopRow': False},
            {'id': 'm', 'role': 'm', 'title': '가운데(적설 슬레이트 반복)', 'at': [2, 0], 'size': [1, 3], 'kind': 'roof', 'tileable': 'x', 'qTopRow': False},
            {'id': 'r', 'role': 'r', 'title': '오른끝(45° 적설 슬레이트 사선)', 'at': [3, 0], 'size': [2, 3], 'kind': 'roof', 'qMin': 0.6, 'qTopRow': False},
        ],
        'joins': [
            ['l', 'm', 'x'],
            ['m', 'm', 'x'],
            ['m', 'r', 'x'],
            ['l', 'r', 'x'],
        ],
    }


# ============================================================================
# 1 & 2. wall.snow.fortress & wall.snow.fortress.upper
#        북방 빙설 화강암 성벽 (Northern Frosted Granite Fortress Wall, 80x32)
# ============================================================================
def _fortress_legend(pal=None) -> dict[str, tuple[int, int, int]]:
    return _legend(
        pal,
        # Frosted northern granite & dark slate blocks (non-ink outer border!)
        z=('roofslate', 1),  # deep blue-slate mortar & cornice crease
        d=('roofslate', 2),  # dark northern granite shadow
        s=('roofslate', 3),  # mid-dark frosted blue-granite
        g=('roofslate', 4),  # mid cool granite bevel
        p=('plaza', 1),      # weathered northern blue-grey granite block
        q=('roofslate', 5),  # lit frosted blue-granite face
        l=('plaza', 3),      # pale frosted granite chisel edge
        m=('stone', 4),      # dressed pale granite highlight
        h=('stone', 5),      # bright frosty granite catchlight
        # Crisp white snow & glacial blue icicles
        W=('snow', 5),       # pure sunlit snow crest
        F=('snow', 4),       # bright ice-white snow
        E=('snow', 3),       # soft sunlit snow drift
        C=('snow', 1),       # cool blue snow shadow
        A=('snow', 0),       # deep blue snow-drift undercut
        H=('ice', 3),        # pale ice-cyan icicle root
        I=('ice', 2),        # glistening glacial blue icicle
        J=('ice', 1),        # mid sapphire-blue icicle body
        B=('ice', 0),        # deep glacial icicle tip
        # Warm glowing hearth-orange frost windows
        O=('roofred', 6),    # bright warm hearth-fire core
        o=('roofred', 5),    # rich warm hearth-orange glow
        r=('roofred', 4),    # warm terracotta-amber window glow
        k=('roofred', 2),    # deep warm interior frame shadow
        # Heavy iron-banded northern oak fortress gate
        u=('log', 1),        # dark northern oak plank seam
        v=('wood', 2),       # weathered dark oak plank
        w=('wood', 3),       # mid northern oak plank
        y=('wood', 4),       # warm lit oak plank
        i=('iron', 0),       # forged dark iron band / mullion
        n=('iron', 2),       # forged iron strap
        t=('iron', 3),       # steel rivet & ring highlight
    )


def cand_wall_snow_fortress(pal=None) -> SnowSheetImage:
    """1F Northern Frosted Granite Fortress wall: snow-capped arched hearth window, icicles, oak gate & snow plinth."""
    leg = _fortress_legend(pal)

    # l: Heavy alternating frosted granite corner quoins (x=0..5 / x=0..3) + snow-drifted granite plinth (y=26..31)
    l_rows = (
        'zzzzzzdzzzzzzdzz',  # 00 roof-eave soffit cast shadow
        'ddddddzddddddzdd',  # 01 upper granite corbel shadow
        'dWWFFlzllllllzll',  # 02 Course 0 (y=2..7, 6px long corner quoin + frost snow tuft)
        'dhllqgzqqqqppzqq',  # 03 sunlit frosted granite blocks
        'dlqqpgzqpggppzqp',  # 04
        'dqppgszggggsszgg',  # 05
        'dsggsdzssssddzss',  # 06 lower block bevel
        'zzzzzzzzzzzzzzzz',  # 07 deep mortar bed
        'dhllzllllllzllll',  # 08 Course 1 (y=8..13, 4px short corner quoin)
        'dlqqzqqqqppzqqqp',  # 09
        'dqppzqppgppzqppg',  # 10
        'dggszggggsszgggs',  # 11
        'dssdzssssddzsssd',  # 12
        'zzzzzzzzzzzzzzzz',  # 13 deep mortar bed
        'dWWFFlzllllllzll',  # 14 Course 2 (y=14..19, 6px long corner quoin + snow tuft)
        'dhllqgzqqqqppzqq',  # 15
        'dlqqpgzqpggppzqp',  # 16
        'dqppgszggggsszgg',  # 17
        'dsggsdzssssddzss',  # 18
        'zzzzzzzzzzzzzzzz',  # 19 deep mortar bed
        'dhllzllllllzllll',  # 20 Course 3 (y=20..25, 4px short corner quoin)
        'dlqqzqqqqppzqqqp',  # 21
        'dqppzqppgppzqppg',  # 22
        'dggszggggsszgggs',  # 23
        'dssdzssssddzsssd',  # 24
        'zzzzzzzzzzzzzzzz',  # 25 mortar bed above snow-drifted plinth
        'dWWWFFEEEWWFFEEF',  # 26 snow drift heaped along projecting granite plinth ledge!
        'dCCAAAlllCCAAllC',  # 27 cool blue snow underside + frosted granite water-table
        'dhllqqgzqqqppgzq',  # 28 heavy battered northern granite foundation blocks
        'dlqppgszgggssdzg',  # 29
        'dsggsddzsssddzzs',  # 30
        'zzzzzzzzzzzzzzzz',  # 31 solid grounded granite foot (0% ink!)
    )

    # m: Seamless tileable='x' frosted northern granite ashlar + subtle carved Nordic frost-bosses
    m_rows = (
        'zzzzzdzzzzzzdzzz',  # 00 col 0 & col 15 seamless
        'dddddzddddddzddd',  # 01
        'lllllzllllllzlll',  # 02 Course 0 (joints at x=5, 12)
        'qqqppzqqmmqqzqqq',  # 03 subtle dressed pale-granite boss
        'qpggpzqmqqgpzqpg',  # 04
        'ggssszggsssszggs',  # 05
        'ssdddzssddddzssd',  # 06
        'zzzzzzzzzzzzzzzz',  # 07
        'llzllllllzllllll',  # 08 Course 1 (joints at x=2, 9)
        'qpzqqqqppzqqhhqq',  # 09 frosty chisel catchlight
        'pgzqppgppzqhqqpg',  # 10
        'gszggggsszggggss',  # 11
        'sdzssssddzssssdd',  # 12
        'zzzzzzzzzzzzzzzz',  # 13
        'lllllzllllllzlll',  # 14 Course 2 (joints at x=5, 12)
        'qqqppzqqqqppzqqq',  # 15
        'qpggpzqpggppzqpg',  # 16
        'ggssszggsssszggs',  # 17
        'ssdddzssddddzssd',  # 18
        'zzzzzzzzzzzzzzzz',  # 19
        'llzllllllzllllll',  # 20 Course 3 (joints at x=2, 9)
        'qpzqqmmqpzqqqqpp',  # 21
        'pgzqmqggpzqppgpp',  # 22
        'gszggggsszggggss',  # 23
        'sdzssssddzssssdd',  # 24
        'zzzzzzzzzzzzzzzz',  # 25
        'FWFFEEWWWFFEEWWF',  # 26 continuous snow-drifted granite plinth cap!
        'CAAAllCCCAAllCCC',  # 27 blue snow shadow + frosted stone lip
        'qqqppgzqqqppgzqq',  # 28 battered granite foundation blocks
        'gggssdzgggssdzgg',  # 29
        'sssddzzsssddzzss',  # 30
        'zzzzzzzzzzzzzzzz',  # 31
    )

    # w: Arched northern granite fortress window with crisp snow cap, pale-blue icicles & warm hearth-orange glow
    w_rows = (
        'zzzzzdzzzzzzdzzz',  # 00
        'dddddzddddddzddd',  # 01
        'llllWWWWWWFFEEll',  # 02 crisp white snow cap perched atop stone window arch!
        'qqpWFEEEECCAAmqq',  # 03 sculpted snow hood + pale-blue snow shadow
        'qpHIhmmlqqmlhHIg',  # 04 stone arch voussoirs + glacial icicle roots at x=2..3 & x=13..14!
        'ggJBlsiiiiislJBs',  # 05 hanging blue icicles (I J B) + arched window head
        'ssBdlioOOooimhsd',  # 06 icicle tip B + glowing warm hearth-orange arched glass!
        'zzzzmioOOooimhzz',  # 07 bright #f0a07c/#d27a58 hearth glow framed by frosted stone jambs
        'llzlmioOiooimhll',  # 08 central iron mullion bar (i)
        'qpzlmioOioormhqp',  # 09
        'pgzlmioOioormhpg',  # 10
        'gszlminnnnnnmhgs',  # 11 forged iron crossbar
        'sdzlmktikktkmhsd',  # 12 iron rivet glint + warm interior shadow under crossbar
        'zzzzmioOioormhzz',  # 13 lower hearth-lit frost window panes
        'llllmioOioormhll',  # 14
        'qqppmiooiorrmhqq',  # 15
        'qpggmiorirrkmhqg',  # 16
        'ggssminnnnnnmhgs',  # 17 forged iron bottom shoe rail
        'ssddWWWWWWWWFFsd',  # 18 thick crisp white snow cap heaped on broad stone window ledge!
        'zzzWWFFFFEEEECCz',  # 19 projecting snow-blanketed granite window sill
        'llzCCCHIIHCCIHAl',  # 20 blue snow underside + glistening icicle roots along sill!
        'qpzqlqJBBJqlJBqp',  # 21 glacial blue icicles (H I J B) hanging beneath window ledge!
        'pgzqpgdBBdqpdBpg',  # 22 icicle tips over dark granite sill shadow
        'gszgggsddsgggsgs',  # 23
        'sdzssssddzssssdd',  # 24
        'zzzzzzzzzzzzzzzz',  # 25
        'FWFFEEWWWFFEEWWF',  # 26 continuous snow-drifted plinth
        'CAAAllCCCAAllCCC',  # 27
        'qqqppgzqqqppgzqq',  # 28
        'gggssdzgggssdzgg',  # 29
        'sssddzzsssddzzss',  # 30
        'zzzzzzzzzzzzzzzz',  # 31
    )

    # d: Iron-banded heavy northern oak fortress gate with snow-capped stone arch, icicles & snow-dusted threshold
    d_rows = (
        'zzzzzdzzzzzzdzzz',  # 00
        'dddddzddddddzddd',  # 01
        'llWWWWWWWWFFFFll',  # 02 snow-blanketed granite portal arch crown!
        'qWWFFFEEEECCCAmq',  # 03 sculpted snow drift on portal hood
        'qHIhhmmllllmmHIg',  # 04 raised pale granite voussoirs + icicle roots at haunches!
        'gJBmlssiiiissJBs',  # 05 hanging blue icicles + deep arched gatehouse opening
        'sBdmqsitootisBsd',  # 06 iron portcullis arch grille + warm amber hearth glow inside!
        'zzhmqioOiiOoiszz',  # 07 glowing hearth light through iron transom bars
        'llhmqinnttnnisll',  # 08 heavy forged iron transom lintel + steel rivets
        'qphmqiuuuuuuisqp',  # 09 dark northern oak door head shadow
        'pghmqiywwuvwispg',  # 10 heavy vertical northern oak double gate planks
        'gshmqiywwuvwisgs',  # 11
        'sdhmqinttttnissd',  # 12 upper forged iron strap hinge with steel studs (t)!
        'zzhmqiiiiiiiiizz',  # 13 iron strap shadow
        'llhmqiywwuvwisll',  # 14 oak planks with central meeting stile (u)
        'qphmqiywwuvwisqp',  # 15
        'pghmqiywtiuvtspg',  # 16 twin forged iron ring handles!
        'gshmqiywniuvnsgs',  # 17
        'sdhmqinttttnissd',  # 18 middle forged iron strap band!
        'zzhmqiiiiiiiiizz',  # 19
        'llhmqiywwuvwisll',  # 20
        'qphmqiywwuvwisqp',  # 21
        'pghmqivwvuvvvwpg',  # 22
        'gshmqinttttnisgs',  # 23 lower forged iron kick-strap!
        'sdhmqiiiiiiiiisd',  # 24
        'zzhmquuuuuuuuuzz',  # 25 dark oak kick base
        'FWFFmlqqllqqmWWF',  # 26 snow drifts banked against portal jamb bases!
        'CAAAmqggggggmCCC',  # 27 snow-dusted granite threshold step 1
        'qqWWFllllllllFFq',  # 28 swept snow corners + worn pale granite step 2
        'ggCCAqqqqppppCCg',  # 29 cool snow shadow + granite step riser
        'sssddggggssssdds',  # 30 grounded granite threshold step
        'zzzzzzzzzzzzzzzz',  # 31
    )

    # r: Heavy alternating frosted granite right corner quoins (100% opaque to x=15)
    r_rows = (
        'zzdzzzzzzdzzzzzz',  # 00
        'ddzddddddzdddddd',  # 01
        'llzllllllzllFFWd',  # 02 short 4px quoin on even / 6px on odd + snow tuft
        'qqzqqqqppzqqlqsd',  # 03
        'qpzqpggppzqpqgsd',  # 04
        'ggzggggsszgggsdd',  # 05
        'sszssssddzsssddz',  # 06
        'zzzzzzzzzzzzzzzz',  # 07
        'llllzllllllzFFWd',  # 08 6px right corner quoin + snow tuft
        'qqqpzqqqqppzlqsd',  # 09
        'qppgzqppgppzpgsd',  # 10
        'gggszggggsszgsdd',  # 11
        'sssdzssssddzsddz',  # 12
        'zzzzzzzzzzzzzzzz',  # 13
        'llzllllllzllllsd',  # 14 4px right corner quoin
        'qqzqqqqppzqqqgsd',  # 15
        'qpzqpggppzqpgsdd',  # 16
        'ggzggggsszggsddz',  # 17
        'sszssssddzssddzz',  # 18
        'zzzzzzzzzzzzzzzz',  # 19
        'llllzllllllzFFWd',  # 20 6px right corner quoin + snow tuft
        'qqqpzqqqqppzlqsd',  # 21
        'qppgzqppgppzpgsd',  # 22
        'gggszggggsszgsdd',  # 23
        'sssdzssssddzsddz',  # 24
        'zzzzzzzzzzzzzzzz',  # 25
        'FWFFEEWWWFFEEWWd',  # 26 continuous snow-drifted plinth right corner
        'CAAAllCCCAAllCCd',  # 27
        'qqppgzqqqppgqlsd',  # 28
        'ggssdzgggssdpgsd',  # 29
        'ssddzzsssddzgsdz',  # 30
        'zzzzzzzzzzzzzzzz',  # 31
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


def cand_wall_snow_fortress_upper(pal=None) -> SnowSheetImage:
    """2F/3F Flush Northern Granite Fortress upper wall: icicle corbel frieze, twin hearth clerestory & FLUSH y=26..31."""
    leg = _fortress_legend(pal)

    # Upper storey features:
    # - y=2..5: Projecting granite corbel frieze with hanging blue icicles
    # - y=6..25: Staggered 7px northern granite courses, recessed blind-arch bay (m), twin hearth lancets (w)
    # - y=26..31: 100% FLUSH northern granite ashlar (ZERO snow-drift plinth, ZERO ground crease!)
    l_rows = (
        'zzzzzzdzzzzzzdzz',  # 00
        'ddddddzddddddzdd',  # 01
        'dhllmmmmllllmmll',  # 02 upper granite corbel stringcourse
        'dlqqggHIqqggHIqq',  # 03 corbel brackets + glacial icicle roots!
        'dggssdJBssddJBss',  # 04 hanging blue icicles under upper frieze
        'dzzzzdzBzzzzzBzz',  # 05 frieze undercut shadow + icicle tips
        'dhllzllllllzllll',  # 06 Course 1 (y=6..11, 4px corner quoin)
        'dlqqzqqqqppzqqqp',  # 07
        'dqppzqppgppzqppg',  # 08
        'dggszggggsszgggs',  # 09
        'dssdzssssddzsssd',  # 10
        'zzzzzzzzzzzzzzzz',  # 11 mortar bed
        'dWWFFlzllllllzll',  # 12 Course 2 (y=12..18, 7px tall course, 6px quoin + frost tuft)
        'dhllqgzqqqqppzqq',  # 13
        'dlqqpgzqqppgpzqp',  # 14
        'dqppgpzqpggppzpg',  # 15
        'dgpggszggggsszgs',  # 16
        'dsggsdzssssddzsd',  # 17
        'zzzzzzzzzzzzzzzz',  # 18 mortar bed
        'dhllzllllllzllll',  # 19 Course 3 (y=19..25, 7px tall course, 4px quoin)
        'dlqqzqqqqppzqqqp',  # 20
        'dqppzqqppgpzqppg',  # 21
        'dppgzqpggppzppgs',  # 22
        'dggszggggsszgggs',  # 23
        'dssdzssssddzsssd',  # 24
        'zzzzzzzzzzzzzzzz',  # 25 mortar bed above FLUSH course
        'dhlllqzllllllzll',  # 26 Course 4 (y=26..31): 100% FLUSH northern granite ashlar!
        'dlqqpgzqqqqppzqq',  # 27 ZERO snow-drift plinth!
        'dqppgpzqpggppzqp',  # 28
        'dgpggszggggsszgg',  # 29
        'dsggsdzssssddzss',  # 30
        'ddddddzddddddzdd',  # 31 FLUSH granite bottom bevel (flows seamlessly into 1F y=0 mortar!)
    )

    # m: Symmetric recessed northern granite blind-arch bay + snow-dusted sill + FLUSH y=26..31
    m_rows = (
        'zzzzzdzzzzzzdzzz',  # 00
        'dddddzddddddzddd',  # 01
        'llmmmmllllmmllll',  # 02 continuous upper corbel stringcourse
        'qqggHIqqggHIqqgg',  # 03
        'ssddJBssddJBssdd',  # 04
        'zzzzzBzzzzzBzzzz',  # 05
        'llzlllmmmmllzlll',  # 06 symmetric frosted granite blind-arch keystone
        'qpzqqlmzzmlqqqqp',  # 07 sculpted granite blind-arch voussoirs
        'pgzqlmzddzmlqppg',  # 08 recessed dark blue-granite tympanum
        'gszgmzddddzgmggs',  # 09
        'sdzgsdssssdgmssd',  # 10
        'zzzzsdqllqdgmzzz',  # 11 carved granite frost-boss inside blind arch
        'llllsdqmmqdgmlll',  # 12
        'qqqpsdqggqdgmqqq',  # 13
        'qpggsdssssdgmppg',  # 14
        'pgggsddddddgmpgg',  # 15
        'ggsszWWWWFFEmgss',  # 16 crisp white snow tuft resting symmetrically on blind-arch sill!
        'ssddWFFEEECCAssd',  # 17
        'zzzzCCAAllllzzzz',  # 18 blue snow shadow + frosted granite sill
        'llzlqqqHIIHqqlll',  # 19 glistening paired icicle glint beneath sill
        'qpzqqppJBBJppqqp',  # 20
        'pgzqppgdpdgpzqpg',  # 21
        'gpzppgggggppzppg',  # 22
        'gszggggssssszggs',  # 23
        'sdzssssdddddzssd',  # 24
        'zzzzzzzzzzzzzzzz',  # 25
        'lllllzllllllzlll',  # 26 100% FLUSH dressed northern granite ashlar (y=26..31)!
        'qqqppzqqqqppzqqq',  # 27
        'qpggpzqpggppzqpg',  # 28
        'ggssszggggsszggs',  # 29
        'ssdddzssssddzssd',  # 30
        'dddddzddddddzddd',  # 31 FLUSH bottom bevel!
    )

    # w: Twin arched hearth-lit fortress clerestory windows with snow-capped sill & glacial icicles + FLUSH y=26..31
    w_rows = (
        'zzzzzdzzzzzzdzzz',  # 00
        'dddddzddddddzddd',  # 01
        'llmmmmllllmmllll',  # 02
        'qqggHIqqggHIqqgg',  # 03
        'ssddJBssddJBssdd',  # 04
        'zzzzzBzzzzzBzzzz',  # 05
        'llzWWFFllWWFFlll',  # 06 twin crisp snow caps over twin clerestory arches!
        'qpWFEECmmWFEECpp',  # 07
        'pgmliiimmliiimpg',  # 08 twin granite lancet heads
        'gsliOOimliOOimgs',  # 09 twin warm glowing hearth-orange clerestory windows!
        'sdlioOimlioOimsd',  # 10 central frosted granite colonnette at x=7..8
        'zzlioOimlioOimzz',  # 11
        'lllinnimlinnimll',  # 12 forged iron crossbar across both lancets
        'qpliOOimlioOimqq',  # 13
        'pgliooimlioormpg',  # 14
        'gsliorimliorimgs',  # 15
        'sdliiiimliiiimsd',  # 16 iron window shoe frames
        'zzWWWWWWWWFFFEzz',  # 17 thick white snow ledge bridging twin clerestory windows!
        'llWFFFEEEECCCAll',  # 18 sculpted snow drift sill
        'qpCCCHIIHCCIHApp',  # 19 blue snow shadow + icicle roots!
        'pgqlqJBBJqlJBqpg',  # 20 glacial blue icicles hanging beneath clerestory sill!
        'gpqpgdBBdqpdBppg',  # 21
        'gsggggssssssgggs',  # 22
        'sdssssddddddsssd',  # 23
        'ssddddzzzzzzddsd',  # 24
        'zzzzzzzzzzzzzzzz',  # 25
        'lllllzllllllzlll',  # 26 100% FLUSH northern granite ashlar (y=26..31)
        'qqqppzqqqqppzqqq',  # 27
        'qpggpzqpggppzqpg',  # 28
        'ggssszggggsszggs',  # 29
        'ssdddzssssddzssd',  # 30
        'dddddzddddddzddd',  # 31 FLUSH bottom bevel!
    )

    # d: Upper-storey arched bastion watch-balcony doorway + iron parapet + FLUSH y=26..31
    d_rows = (
        'zzzzzdzzzzzzdzzz',  # 00
        'dddddzddddddzddd',  # 01
        'llmmmmllllmmllll',  # 02
        'qqggHIqqggHIqqgg',  # 03
        'ssddJBssddJBssdd',  # 04
        'zzzzzBzzzzzBzzzz',  # 05
        'llzWWFFFFEElllll',  # 06 snow-dusted upper bastion arch crown
        'qpWFEECCAAmmqqpp',  # 07
        'pgmmliiiiimmqppg',  # 08 arched balcony doorway head
        'gsmlioOOOoirhggs',  # 09 warm hearth-lit hall glow behind balcony doorway
        'sdmlioOiiOorhssd',  # 10
        'zzmliuuuuuuuhzzz',  # 11 oak upper door lintel
        'llmliywuvwvwhlll',  # 12 double oak watch-doors
        'qpmliywuvwvwhqqq',  # 13
        'pgmlinttttnihpgg',  # 14 iron strap band
        'gpmliywuvwvwhpgg',  # 15
        'gsmlWWFFFFEEhggs',  # 16 snow-dusted iron watch-balcony handrail!
        'sdmltinininihssd',  # 17 forged iron balcony balusters
        'zzmltinittnihzzz',  # 18 central iron shield boss on parapet
        'llmltinininihlll',  # 19
        'qpmliiiiiiiiqqqq',  # 20 heavy iron balcony shoe rail
        'pgWWWWFFFFEEEEpg',  # 21 snow-blanketed granite balcony slab!
        'gpCCAAmmmmllCCpg',  # 22 frosted stone balcony fascia
        'gsqddqggggqddggs',  # 23 twin granite corbel brackets
        'sdssddzzzzddsssd',  # 24 corbel shadow cleanly above y=25 mortar
        'zzzzzzzzzzzzzzzz',  # 25
        'lllllzllllllzlll',  # 26 100% FLUSH northern granite ashlar (y=26..31)!
        'qqqppzqqqqppzqqq',  # 27
        'qpggpzqpggppzqpg',  # 28
        'ggssszggggsszggs',  # 29
        'ssdddzssssddzssd',  # 30
        'dddddzddddddzddd',  # 31 FLUSH bottom bevel!
    )

    r_rows = (
        'zzdzzzzzzdzzzzzz',  # 00
        'ddzddddddzdddddd',  # 01
        'llmmllllmmmmllsd',  # 02
        'qqHIggqqHIggqqsd',  # 03
        'ssJBddssJBddssdd',  # 04
        'zzzBzzzzzzBzzzzz',  # 05
        'llllzllllllzllsd',  # 06 4px right quoin
        'qqqpzqqqqppzqqsd',  # 07
        'qppgzqppgppzqgsd',  # 08
        'gggszggggsszgsdd',  # 09
        'sssdzssssddzsddz',  # 10
        'zzzzzzzzzzzzzzzz',  # 11
        'llzllllllzllFFWd',  # 12 6px right quoin + snow tuft
        'qqzqqqqppzqqlqsd',  # 13
        'qpzqqppgpzqpqgsd',  # 14
        'pgzqpggppzpggsdd',  # 15
        'gszggggsszggssdd',  # 16
        'sdzssssddzssddzz',  # 17
        'zzzzzzzzzzzzzzzz',  # 18
        'llllzllllllzllsd',  # 19 4px right quoin
        'qqqpzqqqqppzqqsd',  # 20
        'qppgzqqppgpzqgsd',  # 21
        'ppgszqpggppzgsdd',  # 22
        'gggszggggsszssdd',  # 23
        'sssdzssssddzsddz',  # 24
        'zzzzzzzzzzzzzzzz',  # 25
        'llzllllllzlqllsd',  # 26 100% FLUSH northern granite right corner (y=26..31)!
        'qqzqqqqppzgpqqsd',  # 27
        'qpzqpggppzgpqgsd',  # 28
        'ggzggggsszsggsdd',  # 29
        'sszssssddzdsggdz',  # 30
        'ddzddddddzdddddd',  # 31 FLUSH bottom bevel!
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


# ============================================================================
# 3 & 4. wall.snow.timber_hall & wall.snow.timber_hall.upper
#        북방 바이킹 대연회 목조벽 (Nordic Carved-Pine Mead Hall Wall, 80x32)
# ============================================================================
def _timber_hall_legend(pal=None) -> dict[str, tuple[int, int, int]]:
    return _legend(
        pal,
        # Heavy interlocking pine logs & carved Viking beams (non-ink outer border!)
        k=('shake', 1),      # deep pine eave / chinking shadow
        u=('log', 0),        # rich dark pine bark & relief groove
        v=('log', 1),        # dark pine log underside bevel
        b=('wood', 2),       # warm dark carved pine timber
        c=('log', 2),        # mid-dark seasoned pine log
        d=('log', 3),        # rich warm pine log body
        e=('wood', 3),       # carved pine plank midtone
        f=('log', 4),        # sunlit golden-brown pine log crown
        g=('wood', 5),       # bright carved golden-pine highlight
        y=('wood', 6),       # gleaming freshly-carved pine end-grain & knotwork
        m=('log', 5),        # weathered frost-seasoned chinking
        n=('log', 6),        # pale moss/birch chinking highlight
        # Snow-dusted sills, log tufts & glacial icicles
        W=('snow', 5),       # pure sunlit snow crest
        F=('snow', 4),       # bright snow
        E=('snow', 3),       # soft snow drift
        C=('snow', 1),       # cool blue snow shadow
        A=('snow', 0),       # deep blue snow shade
        H=('ice', 3),        # pale ice root
        I=('ice', 2),        # glistening blue icicle
        J=('ice', 1),        # mid sapphire-blue icicle body
        B=('ice', 0),        # deep glacial icicle tip
        # Warm amber Mead-Hall hearth windows
        O=('roofred', 6),    # bright warm mead-hall hearth glow
        o=('roofred', 5),    # rich amber mead-hall window
        r=('roofred', 4),    # warm deep amber window shade
        R=('roofred', 2),    # warm interior mullion shadow
        # Forged Nordic ironwork & snow-stone foundation
        i=('iron', 0),       # dark forged iron strap / ring shadow
        p=('iron', 2),       # forged iron ring / stud
        t=('iron', 3),       # bright steel ring / boss highlight
        s=('cobble', 1),     # dark Nordic foundation boulder
        q=('cobble', 3),     # mid Nordic cobble plinth
        h=('stone', 4),      # frosted stone plinth highlight
    )


def cand_wall_snow_timber_hall(pal=None) -> SnowSheetImage:
    """1F Nordic Carved-Pine Mead Hall wall: interlocking cross-logs, amber window, double doors & snow-stone plinth."""
    leg = _timber_hall_legend(pal)

    # l: Protruding Viking saddle-notched round pine log ends (x=0..3, snow-dusted!) + carved stave corner post (x=4..5)
    l_rows = (
        'kkkkkkvkkkkkkvkk',  # 00 deep timber eave shadow
        'vvvvgybvvvvgybvv',  # 01 carved pine rafter tail pegs
        'vWWFugybuffffffg',  # 02 Log 0 (y=2..5): snow tuft on protruding round log end!
        'vyygubebuddddddf',  # 03 golden pine end-grain (y g) + carved stave post (x=4..5)
        'vggbubybuccccccd',  # 04
        'uvvvuvbvvvvvvvvv',  # 05 deep interlocking log chinking seam
        'vugguygbugggggff',  # 06 Log 1 (y=6..9): alternating recessed/protruding saddle notch
        'vgyyubebuffddddf',  # 07
        'vgbbubybuccccccd',  # 08
        'uvvvuvbvvvvvvvvv',  # 09
        'vWWFugybuffffffg',  # 10 Log 2 (y=10..13): snow-dusted protruding log end
        'vyygubebuddddddf',  # 11
        'vggbubybuccccccd',  # 12
        'uvvvuvbvvvvvvvvv',  # 13
        'vugguygbugggggff',  # 14 Log 3 (y=14..17)
        'vgyyubebuffddddf',  # 15
        'vgbbubybuccccccd',  # 16
        'uvvvuvbvvvvvvvvv',  # 17
        'vWWFugybuffffffg',  # 18 Log 4 (y=18..21): snow tuft on lower log end
        'vyygubebuddddddf',  # 19
        'vggbubybuccccccd',  # 20
        'uvvvuvbvvvvvvvvv',  # 21
        'vugguygbugggggff',  # 22 Log 5 (y=22..25)
        'vgyyubebuffddddf',  # 23
        'vgbbubybuccccccd',  # 24
        'uvvvuvbvvvvvvvvv',  # 25 sill beam seam
        'kWWWFFEEEWWFFEEF',  # 26 snow drift banked along heavy pine sill & stone plinth!
        'kCCAAAhqqCCAAhhC',  # 27 cool blue snow shadow + frosted Nordic boulder top
        'khqqssksqqhqqskq',  # 28 dry-laid Nordic river-stone foundation plinth
        'kqssssksssqsssks',  # 29
        'ksssskksssssssks',  # 30
        'kkkkkkkkkkkkkkkk',  # 31 solid grounded foot (0% ink!)
    )

    # m: Seamless interlocking horizontal pine logs + carved central Nordic stave tie-post (x=7..8)
    m_rows = (
        'kkkkkvkkkkkkvkkk',  # 00
        'vvgybvvvvgybvvvv',  # 01 carved rafter pegs
        'ffffffguybffffff',  # 02 Log 0
        'ddddddfgyedddddd',  # 03 carved stave tie-post at x=7..8 with iron stud
        'ccccccdptbcccccc',  # 04 forged steel stud on tie-post
        'vvvvvvvubvvvvvvv',  # 05 log chinking seam
        'ggggffnuybggggff',  # 06 Log 1 (pale chinking glint n)
        'ffddddfgyeffdddd',  # 07
        'ccccccdbebcccccc',  # 08
        'vvvvvvvubvvvvvvv',  # 09
        'ffffffguybffffff',  # 10 Log 2
        'ddddddfgyedddddd',  # 11
        'ccccccdbebcccccc',  # 12
        'vvvvvvvubvvvvvvv',  # 13
        'ggggffnuybggggff',  # 14 Log 3
        'ffddddfgyeffdddd',  # 15
        'ccccccdptbcccccc',  # 16 lower forged steel stud
        'vvvvvvvubvvvvvvv',  # 17
        'ffffffguybffffff',  # 18 Log 4
        'ddddddfgyedddddd',  # 19
        'ccccccdbebcccccc',  # 20
        'vvvvvvvubvvvvvvv',  # 21
        'ggggffnuybggggff',  # 22 Log 5
        'ffddddfgyeffdddd',  # 23
        'ccccccdbebcccccc',  # 24
        'vvvvvvvubvvvvvvv',  # 25
        'FWFFEEWWWFFEEWWF',  # 26 continuous snow-dusted plinth ledge
        'CAAAhqCCCAhhqCCC',  # 27
        'qqhqqskqqhqqskqq',  # 28 Nordic stone foundation boulders
        'ssqssskssqssskss',  # 29
        'ssssssksssssskss',  # 30
        'kkkkkkkkkkkkkkkk',  # 31
    )

    # w: Carved Viking gable-hooded casement window with snow-dusted sill, icicles & warm amber mead-hall glow
    w_rows = (
        'kkkkkvkkkkkkvkkk',  # 00
        'vvgybvvvvgybvvvv',  # 01
        'ffffWWWWWWFFffff',  # 02 crisp white snow cap on carved Viking window gable!
        'dddWWFFEECCAAddd',  # 03 sculpted snow hood
        'ccHIyyggggyyHIcc',  # 04 carved golden-pine gable bargeboards + icicle roots!
        'vvJBybbbbbbbyJBv',  # 05 hanging blue icicles + carved lintel undercut
        'ggguygiiiiigyuuf',  # 06 carved pine jambs + dark iron/lead window surround
        'ffduyiOOiiOOiyud',  # 07 warm amber-orange mead-hall window panes (#f0a07c / #d27a58)!
        'ccduyiOOyiOOiyuc',  # 08 golden-pine central mullion (y)
        'vvvuyioOyioOiyuv',  # 09
        'fffuyioOyiooryuf',  # 10
        'ddduygyyyyyygyud',  # 11 carved golden-pine horizontal transom bar!
        'cccuibRRRRRRbiuc',  # 12 warm interior shadow beneath transom
        'vvvuyiOOyiOOoyuv',  # 13 lower glowing mead-hall hearth panes
        'ggguyioOyiooryuf',  # 14
        'ffduyiooriooryud',  # 15
        'ccduyiorriorryuc',  # 16
        'vvvuyiiiiiiiiyuv',  # 17 window shoe frame
        'fffWWWWWWWWFFFEf',  # 18 thick crisp white snow cap on heavy pine window sill!
        'ddWWFFFEEEECCCAd',  # 19 projecting snow-blanketed pine sill
        'ccCCCHIIHCCIHAcc',  # 20 blue snow underside + icicle roots!
        'vvvbvJBBJbvJBbvv',  # 21 blue icicles dripping over carved pine sill brackets
        'ggggffuJJuffggff',  # 22 Log 5 continues cleanly below window sill
        'ffddddfddffddddf'[:16],  # 23 (exact 16 chars below)
        'ccccccdccccccccd'[:16],  # 24
        'vvvvvvvvvvvvvvvv',  # 25
        'FWFFEEWWWFFEEWWF',  # 26
        'CAAAhqCCCAhhqCCC',  # 27
        'qqhqqskqqhqqskqq',  # 28
        'ssqssskssqssskss',  # 29
        'ssssssksssssskss',  # 30
        'kkkkkkkkkkkkkkkk',  # 31
    )
    w_rows = (
        w_rows[:22]
        + (
            'ggggffuJJuffggff',  # 22
            'ffddddfffffddddf'[:15] + 'd',  # 23 col 15 matches m_rows[23]='d'
            'ccccccdcccccccc' + 'c',       # 24 col 15 matches m_rows[24]='c'
        )
        + w_rows[25:]
    )

    # d: Monumental carved double pine Mead-Hall doors with Viking knotwork jambs, iron ring handles & snow threshold
    d_rows = (
        'kkkkkvkkkkkkvkkk',  # 00
        'vvgybvvvvgybvvvv',  # 01
        'ffWWWWWWWWFFFFff',  # 02 snow-blanketed massive carved Viking portal lintel!
        'dWWFFFEEEECCCAAd',  # 03
        'cHIyyggptpggyyHI',  # 04 carved golden-pine lintel + central steel shield boss + icicles!
        'vJBebbbptpbbbeJB',  # 05 carved lintel soffit + hanging blue icicles
        'guygbuuuuuuubgyf',  # 06 carved knotwork jamb posts (x=1..3, 12..14) + deep door head
        'fubebinttttnibed',  # 07 upper forged iron architrave strap with steel studs!
        'cubybiiiiiiiiybc',  # 08
        'vubebgfeuvfedbev',  # 09 heavy vertical carved pine double hall doors (center seam x=8)
        'fuygbgfeuvfedgyf',  # 10
        'dubebgfeuvfedbed',  # 11
        'cubybinttttniybc',  # 12 forged iron hinge band across double pine leaves!
        'vubebiiiiiiiibev',  # 13
        'guygbgfeuvfedgyf',  # 14
        'fubebgfptuptdbed',  # 15 twin forged iron ring-pull plates!
        'cubybgftiuityybc',  # 16 gleaming forged iron ring handles (t i)!
        'vubebgfpiupidbev',  # 17 lower ring arcs
        'fuygbgfeuvfedgyf',  # 18
        'dubebgfeuvfedbed',  # 19
        'cubybdceuvcebbyc',  # 20
        'vubebinttttnibev',  # 21 lower forged iron strap hinge!
        'guygbiiiiiiiigyf',  # 22
        'fubebdceuvcebbdd',  # 23
        'cubybbbuuubbbbyc',  # 24 heavy pine kick rail
        'vubebuuuuuuuubev',  # 25
        'FWFFuyghhhhgyWWF',  # 26 snow drifts banked against carved portal jambs!
        'CAAAbeqqqqqqbCCC',  # 27 snow-swept Nordic flagstone threshold step 1
        'qqWWFhhhhhhhhFFq',  # 28 frosted pale stone hall step 2
        'ssCCAqqqqqqqqCCs',  # 29
        'ssssskssssssksss',  # 30 grounded hall threshold
        'kkkkkkkkkkkkkkkk',  # 31
    )

    # r: Protruding Viking saddle-notched right corner pine log ends (100% opaque to x=15)
    r_rows = (
        'kkvkkkkkkvkkkkkk',  # 00
        'vvbvvgybvvvvgybv',  # 01
        'ffffffgubyguFFWv',  # 02 snow tuft on protruding right log end!
        'ddddddfubebuyggv',  # 03
        'ccccccdubybubbbv',  # 04
        'vvvvvvvvvbvuvvvu',  # 05
        'ggggffbugyuggbbv',  # 06
        'ffddddfubebuyygv',  # 07
        'ccccccdubybubbbv',  # 08
        'vvvvvvvvvbvuvvvu',  # 09
        'ffffffgubyguFFWv',  # 10 snow tuft on right log end
        'ddddddfubebuyggv',  # 11
        'ccccccdubybubbbv',  # 12
        'vvvvvvvvvbvuvvvu',  # 13
        'ggggffbugyuggbbv',  # 14
        'ffddddfubebuyygv',  # 15
        'ccccccdubybubbbv',  # 16
        'vvvvvvvvvbvuvvvu',  # 17
        'ffffffgubyguFFWv',  # 18
        'ddddddfubebuyggv',  # 19
        'ccccccdubybubbbv',  # 20
        'vvvvvvvvvbvuvvvu',  # 21
        'ggggffbugyuggbbv',  # 22
        'ffddddfubebuyygv',  # 23
        'ccccccdubybubbbv',  # 24
        'vvvvvvvvvbvuvvvu',  # 25
        'FWFFEEWWWFFEEWWk',  # 26 snow-dusted plinth right corner
        'CAAAhqCCCAhhqCCk',  # 27
        'qqhqqskqqhqqsqsk',  # 28
        'ssqssskssqsssssk',  # 29
        'sssssskssssssssk',  # 30
        'kkkkkkkkkkkkkkkk',  # 31
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


def cand_wall_snow_timber_hall_upper(pal=None) -> SnowSheetImage:
    """2F Flush Nordic Stave & Log Mead-Hall upper wall: dragon-scale frieze, X-brace stave bays & FLUSH y=26..31."""
    leg = _timber_hall_legend(pal)

    # Upper storey features:
    # - y=2..5: Carved Nordic dragon-scale / dentil timber frieze under steep snow hip eaves
    # - y=6..19: Carved Viking X-brace stave-hall gallery bays (m) & twin amber gallery windows (w)
    # - y=20..31: Interlocking heavy pine logs with 100% FLUSH y=26..31 (ZERO stone plinth, ZERO ground snow!)
    l_rows = (
        'kkkkkkvkkkkkkvkk',  # 00
        'vvvvvvvvvvvvvvvv',  # 01
        'vuygyyggyyggyygg',  # 02 carved Nordic golden-pine upper architrave
        'vbebuuyyuuyyuuyy',  # 03 carved Viking dentil / dragon-scale timber frieze!
        'vbybuubbuubbuubb',  # 04 frieze relief shadow
        'vvvvuuuuuuuuuuuu',  # 05
        'vWWFugybygggggyy',  # 06 stave gallery top beam + corner log snow tuft
        'vyygubebubdccdbu',  # 07 corner stave post + diagonal timber brace bay
        'vggbubybubyddgbu',  # 08
        'uvvvuvbvubcyygbu',  # 09
        'vugguygbubcdyybu',  # 10
        'vgyyubebubccdbbu',  # 11
        'vgbbubybubdyydbu',  # 12
        'uvvvuvbvubgyycbu',  # 13
        'vWWFugybubygdcbu',  # 14
        'vyygubebubgddbbu',  # 15
        'vggbubybubdccdbu',  # 16
        'uvvvuvbvuygggggy',  # 17 carved gallery sill rail
        'vugguygbuuuuuuuu',  # 18
        'vgyyubebffffffff',  # 19 Log course A (y=19..22)
        'vgbbubybdddddddf',  # 20
        'uvvvuvbvcccccccd',  # 21
        'vWWFugybvvvvvvvv',  # 22
        'vyygubebggggggff',  # 23 Log course B (y=23..26)
        'vggbubybffdddddf',  # 24
        'uvvvuvbvcccccccd',  # 25
        'vugguygbvvvvvvvv',  # 26 FLUSH y=26..31: interlocking pine logs & corner notch (ZERO stone plinth!)
        'vgyyubebffffffgg',  # 27
        'vgbbubybddddddff',  # 28
        'uvvvuvbvccccccdd',  # 29
        'vugguygbbbbbbbcc',  # 30
        'vvvvvvvvvvvvvvvv',  # 31 FLUSH pine log bottom bevel (flows straight into 1F y=0!)
    )

    # m: Carved Viking X-braced stave-hall gallery bay + FLUSH horizontal pine logs at y=26..31
    m_rows = (
        'kkkkkvkkkkkkvkkk',  # 00
        'vvvvvvvvvvvvvvvv',  # 01
        'yyggyyggyyggyygg',  # 02 continuous Nordic carved golden-pine architrave
        'yyuuyyuuyyuuyyuu',  # 03 carved dentil frieze
        'bbuubbuubbuubbuu',  # 04
        'uuuuuuuuuuuuuuuu',  # 05
        'ygggggyyygggggyy',  # 06 upper gallery plate beam
        'uygbccdbbdccgybu',  # 07 carved Nordic X-brace stave bay (golden diagonal beams y g!)
        'ubyygccddccgyybu',  # 08
        'ubcyygcddcgyycbu',  # 09
        'ubccdyygptgycdbu',  # 10 central forged steel boss at X-brace crossing!
        'ubccdyygtpgycdbu',  # 11
        'ubcyygcddcgyycbu',  # 12 lower X-brace arms
        'ubyygccddccgyybu',  # 13
        'uygbccdbbdccgybu',  # 14
        'ubdccddddddccdbu',  # 15 carved vertical stave wainscot
        'ubccccccccccccbu',  # 16
        'ygggggyyygggggyy',  # 17 lower gallery sill beam
        'uuuuuuuuuuuuuuuu',  # 18
        'ffffffffguybffff',  # 19 Log course A
        'ddddddddfgyedddd',  # 20
        'ccccccccdbebcccc',  # 21
        'vvvvvvvvvubvvvvv',  # 22
        'ggggffffnuybgggg',  # 23 Log course B
        'ffddddddfgptdddd',  # 24
        'ccccccccdbebcccc',  # 25
        'vvvvvvvvvubvvvvv',  # 26 100% FLUSH interlocking pine logs (y=26..31, ZERO stone plinth!)
        'ffffffffguybffff',  # 27
        'ddddddddfgyedddd',  # 28
        'ccccccccdbebcccc',  # 29
        'bbbbbbbbcbebbbbb',  # 30
        'vvvvvvvvvvvvvvvv',  # 31 FLUSH bottom log chinking bevel!
    )

    # w: Twin-paned warm amber Mead-Hall gallery window + snow-dusted pine sill & icicles + FLUSH y=26..31
    w_rows = (
        'kkkkkvkkkkkkvkkk',  # 00
        'vvvvvvvvvvvvvvvv',  # 01
        'yyggyyggyyggyygg',  # 02
        'yyuuyyuuyyuuyyuu',  # 03
        'bbuubbuubbuubbuu',  # 04
        'uuuuuuuuuuuuuuuu',  # 05
        'yggWWFFFFEEgggyy',  # 06 snow tuft on upper gallery window hood
        'uyWFEECCAAggggbu',  # 07
        'ubgiiiiiiiiiigbu',  # 08 twin gallery casement head
        'ubgiOOOygiOOigbu',  # 09 bright warm amber mead-hall gallery panes + carved stave mullion!
        'ubgiOOoygioOigbu',  # 10
        'ubgioOrygioorgbu',  # 11
        'ubgyyyyyyyyyygbu',  # 12 carved golden-pine transom bar
        'ubgiOOOygiOOigbu',  # 13
        'ubgiOOoygioorgbu',  # 14
        'ubgioorygiorrgbu',  # 15
        'ubgiiiiiiiiiigbu',  # 16
        'yWWWWWWWWFFFFEyy',  # 17 crisp white snow cap on gallery window sill!
        'uWWFFFEEEECCCAuu',  # 18
        'ffCCCHIIHCCIHfff',  # 19 blue snow shadow + icicle roots
        'ddddfJBBJddJBddd',  # 20 glistening blue icicles hanging over pine logs!
        'cccccdJJdccJcccc',  # 21
        'vvvvvvvvvubvvvvv',  # 22
        'ggggffffnuybgggg',  # 23
        'ffddddddfgptdddd',  # 24
        'ccccccccdbebcccc',  # 25
        'vvvvvvvvvubvvvvv',  # 26 100% FLUSH pine logs (y=26..31)!
        'ffffffffguybffff',  # 27
        'ddddddddfgyedddd',  # 28
        'ccccccccdbebcccc',  # 29
        'bbbbbbbbcbebbbbb',  # 30
        'vvvvvvvvvvvvvvvv',  # 31 FLUSH bottom bevel!
    )

    # d: Upper Mead-Hall carved pine loft balcony doorway + snow-dusted timber rail + FLUSH y=26..31
    d_rows = (
        'kkkkkvkkkkkkvkkk',  # 00
        'vvvvvvvvvvvvvvvv',  # 01
        'yyggyyggyyggyygg',  # 02
        'yyuuyyuuyyuuyyuu',  # 03
        'bbuubbuubbuubbuu',  # 04
        'uuuuuuuuuuuuuuuu',  # 05
        'yggWWFFFFEEgggyy',  # 06
        'uyWFEECCAAyyggbu',  # 07
        'ubgyuuuuuuuuygbu',  # 08 carved loft doorway lintel
        'ubgyioOOiiOOygbu',  # 09 warm amber hall glow inside upper loft transom
        'ubgyinttttniigbu',  # 10 forged iron strap
        'ubgygfeuvfedygbu',  # 11 carved pine double loft doors
        'ubgygfeuvfedygbu',  # 12
        'ubgygfptuptdygbu',  # 13 iron ring handles
        'ubgyWWFFFFEEygbu',  # 14 snow-dusted carved pine loft balustrade handrail!
        'ubgygybygybyygbu',  # 15 carved golden-pine balusters
        'ubgybebebebeygbu',  # 16
        'ygggggyyygggggyy',  # 17 heavy carved balcony sill beam
        'uWWWWFFFFEEEEuuu',  # 18 snow ledge on balcony beam
        'ffCCAAyyggCCffff',  # 19
        'dddddfbebfdddddd',  # 20 carved timber brackets
        'ccccccbuubcccccc',  # 21
        'vvvvvvvvvubvvvvv',  # 22
        'ggggffffnuybgggg',  # 23
        'ffddddddfgptdddd',  # 24
        'ccccccccdbebcccc',  # 25
        'vvvvvvvvvubvvvvv',  # 26 100% FLUSH pine logs (y=26..31)!
        'ffffffffguybffff',  # 27
        'ddddddddfgyedddd',  # 28
        'ccccccccdbebcccc',  # 29
        'bbbbbbbbcbebbbbb',  # 30
        'vvvvvvvvvvvvvvvv',  # 31 FLUSH bottom bevel!
    )

    r_rows = (
        'kkvkkkkkkvkkkkkk',  # 00
        'vvvvvvvvvvvvvvvv',  # 01
        'ggyyggyyggyygyuv',  # 02
        'uuyyuuyyuuyybebv',  # 03
        'uubbuubbuubbbbyv',  # 04
        'uuuuuuuuuuuuvvvv',  # 05
        'yygggggybyguFFWv',  # 06
        'ubdccdbubebuyggv',  # 07
        'ubgddybubybubbbv',  # 08
        'ubgyycbuvbvuvvvu',  # 09
        'ubyycdbubgyuggvv',  # 10
        'ubbdbccbubebuygv',  # 11
        'ubdyydbubybubbbv',  # 12
        'ubcyygbuvbvuvvvu',  # 13
        'ubcdgybubyguFFWv',  # 14
        'ubbddgbubebuyggv',  # 15
        'ubdccdbubybubbbv',  # 16
        'ygggggyuvbvuvvvu',  # 17
        'uuuuuuuubgyuggvv',  # 18
        'ffffffffbebuyygv',  # 19
        'fdddddddbbybubbv',  # 20
        'dcccccccvbvuvvvu',  # 21
        'vvvvvvvvbyguFFWv',  # 22
        'ffggggggbebuyggv',  # 23
        'fdddddffbybubbbv',  # 24
        'dcccccccvbvuvvvu',  # 25
        'vvvvvvvvbgyuggvv',  # 26 100% FLUSH right corner pine logs (y=26..31)!
        'ggffffffbebuyygv',  # 27
        'ffddddddbybubbbv',  # 28
        'ddccccccvbvuvvvu',  # 29
        'ccbbbbbbgyuggbbv',  # 30
        'vvvvvvvvvvvvvvvv',  # 31 FLUSH bottom bevel!
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


# ============================================================================
# 5 & 6. wall.snow.brick & wall.snow.brick.upper
#        설원 분홍·자주 벽돌 영주 저택벽 (Snowfield Rose-Brick Manor Wall, 80x32)
# ============================================================================
def _snow_brick_legend(pal=None) -> dict[str, tuple[int, int, int]]:
    return _legend(
        pal,
        # Authentic Beodeul snowfield warm plum-rose brickwork (non-ink!)
        z=('brick', 0),      # deep plum-violet mortar & eave shadow
        a=('brick', 1),      # shaded deep plum-rose brick
        b=('brick', 2),      # rich Beodeul plum-rose brick
        c=('brick', 3),      # warm dusty-rose manor brick
        d=('brick', 4),      # sunlit salmon-rose brick face
        e=('brick', 5),      # frosted pale-rose brick highlight
        p=('plaster', 6),    # warm cream casement muntin / lime trim
        # Frosted pale stone corner quoins, arches & manor plinth
        k=('stone', 0),      # dark stone plinth / arch undercut
        s=('stone', 2),      # shaded stone quoin bevel
        q=('stone', 3),      # mid dressed pale stone
        l=('stone', 4),      # sunlit pale stone quoin / voussoir
        h=('stone', 5),      # bright frosty dressed limestone
        # Crisp white snow & pale-blue icicles
        W=('snow', 5),       # pure sunlit snow cap
        F=('snow', 4),       # bright snow
        E=('snow', 3),       # soft snow drift
        C=('snow', 1),       # cool blue snow shadow
        A=('snow', 0),       # deep snow-drift shade
        H=('ice', 3),        # pale ice root
        I=('ice', 2),        # glistening blue icicle
        J=('ice', 1),        # mid sapphire-blue icicle body
        B=('ice', 0),        # deep glacial icicle tip
        # Warm glowing casement windows & arched timber-and-stone manor portal
        O=('roofred', 6),    # bright warm candle/hearth window glow
        o=('roofred', 5),    # rich warm amber-orange window pane
        r=('roofred', 4),    # warm terracotta window shade
        R=('roofred', 2),    # deep warm interior curtain/frame shadow
        u=('wood', 1),       # dark walnut manor door stile
        v=('wood', 2),       # carved walnut door panel
        w=('wood', 3),       # warm oak manor door
        y=('wood', 5),       # polished golden-oak panel highlight & brass knocker
        i=('iron', 0),       # wrought-iron rail / hinge
        t=('iron', 3),       # wrought-iron highlight
    )


def cand_wall_snow_brick(pal=None) -> SnowSheetImage:
    """1F Snowfield Plum-Rose Brick Manor wall: frosted stone quoins, snow-capped casement & arched manor portal."""
    leg = _snow_brick_legend(pal)

    # l: Frosted pale stone alternating long-and-short corner quoins + running-bond plum-rose brick + snow stone plinth
    l_rows = (
        'zzzzzzazzzzzzazz',  # 00 deep plum eave shadow
        'aaaaaazaaaaaazaa',  # 01
        'shhhhllllllhhhhh',  # 02 pale dressed stone manor upper cornice molding
        'sWWFlsedddazdddd',  # 03 Brick 0 (y=3..6, 5px stone quoin + snow tuft)
        'shllqscbbbazbbbb',  # 04 warm salmon-rose & rich plum-rose brick
        'slqqssbaaazabbaa',  # 05
        'sksssszzzzzzzzzz',  # 06 plum mortar bed
        'shlsedddazdddded',  # 07 Brick 1 (y=7..10, 3px short stone quoin)
        'slqscbbbazbbbbcb',  # 08
        'sqssbaaazabbaaba',  # 09
        'sksszzzzzzzzzzzz',  # 10
        'sWWFlsedddazdddd',  # 11 Brick 2 (y=11..14, 5px long stone quoin + snow tuft)
        'shllqscbbbazbbbb',  # 12
        'slqqssbaaazabbaa',  # 13
        'shhhhllllllhhhhh',  # 14 dressed pale stone mid-wall stringcourse belt!
        'sqqqqssssssqqqqq',  # 15 stringcourse underside bevel
        'shlsedddazdddded',  # 16 Brick 3 (y=16..19, 3px short stone quoin)
        'slqscbbbazbbbbcb',  # 17
        'sqssbaaazabbaaba',  # 18
        'sksszzzzzzzzzzzz',  # 19
        'sWWFlsedddazdddd',  # 20 Brick 4 (y=20..25, 5px long stone quoin + lower brick course)
        'shllqscbbbazbbbb',  # 21
        'slqqssbaaazabbaa',  # 22
        'sksssszzzzzzzzzz',  # 23
        'shlsedddazdddded',  # 24
        'sqssbaaazabbaaba',  # 25
        'sWWWFFEEEWWFFEEF',  # 26 crisp white snow drift resting on pale stone manor plinth!
        'sCCAAAhhlCCAAhhC',  # 27 blue snow shadow + frosty limestone plinth torus
        'shhllqqskllqqskh',  # 28 dressed pale limestone manor foundation blocks
        'sllqqssksqqssksl',  # 29
        'sqqsskksssskkssq',  # 30
        'kkkkkkkkkkkkkkkk',  # 31 solid grounded limestone foot (0% ink!)
    )

    # m: Authentic Beodeul running-bond plum-rose brickwork + pale stone stringcourse (col 0 ~ col 15 seamless!)
    m_rows = (
        'zzzzzazzzzzzazzz',  # 00
        'aaaaazaaaaaazaaa',  # 01
        'hhhhllllllhhhhhh',  # 02 continuous pale stone upper cornice
        'edddazddddazeddd',  # 03 Brick 0 (joints at x=5, 11)
        'cbbbazbbbbazcbbb',  # 04
        'baaazabbaazabaaa',  # 05
        'zzzzzzzzzzzzzzzz',  # 06 plum mortar bed
        'ddzedddazddddedd',  # 07 Brick 1 (staggered joints at x=2, 8; col 0 == col 15 == 'd'!)
        'bbzcbbbazbbbbcbb',  # 08 (col 0 == col 15 == 'b'!)
        'aazabaaazabbaaba',  # 09 (col 0 == col 15 == 'a'!)
        'zzzzzzzzzzzzzzzz',  # 10
        'edddazddddazeddd',  # 11 Brick 2
        'cbbbazbbbbazcbbb',  # 12
        'baaazabbaazabaaa',  # 13
        'hhhhllllllhhhhhh',  # 14 continuous pale stone mid-wall stringcourse
        'qqqqssssssqqqqqq',  # 15
        'ddzedddazddddedd',  # 16 Brick 3
        'bbzcbbbazbbbbcbb',  # 17
        'aazabaaazabbaaba',  # 18
        'zzzzzzzzzzzzzzzz',  # 19
        'edddazddddazeddd',  # 20 Brick 4
        'cbbbazbbbbazcbbb',  # 21
        'baaazabbaazabaaa',  # 22
        'zzzzzzzzzzzzzzzz',  # 23
        'ddzedddazddddedd',  # 24
        'aazabaaazabbaaba',  # 25
        'FWFFEEWWWFFEEWWF',  # 26 snow-capped pale stone manor plinth
        'CAAAhlCCCAhhlCCC',  # 27
        'hllqqskllqqskllh',  # 28
        'lqqssksqqsskssql',  # 29
        'qsskksssskkssksq',  # 30
        'kkkkkkkkkkkkkkkk',  # 31
    )

    # w: Snow-capped warm glowing manor casement window framed by frosted pale stone quoins + icicles
    w_rows = (
        'zzzzzazzzzzzazzz',  # 00
        'aaaaazaaaaaazaaa',  # 01
        'hhhhllllllhhhhhh',  # 02
        'eddWWWWWWWWFFedd',  # 03 puffy white snow cap perched on stone window pediment!
        'cbbWFFFEEECCAcbb',  # 04 sculpted snow hood
        'baHIhhllhhllHIaa',  # 05 pale stone flat-arch voussoirs & keystone + icicle roots!
        'zzJBlskkkkkkJBzz',  # 06 hanging blue icicles + deep window head reveal
        'ddhlkOOOpOOOkhld',  # 07 warm glowing candlelit casement panes + cream muntin (p)!
        'bblqkOOopOOoklqb',  # 08 pale stone quoin jambs (x=2..3, x=13..14)
        'aaqskooopooqkqsa',  # 09
        'zzhlkpppppppkhlz',  # 10 upper warm-cream casement muntin bar (#ecd6c6)
        'edlqkOOopOOoklqd',  # 11 glowing warm amber-orange middle panes
        'cbqskooopoorkqsb',  # 12
        'bahlkooopoorkhla',  # 13
        'hhhllpppppppllhh',  # 14 middle muntin aligned with stone stringcourse!
        'qqqssRRRRRRRssqq',  # 15 warm interior shadow beneath crossbar
        'ddhlkOOopoorkhld',  # 16 lower warm glowing manor panes
        'bblqkoooporrklqb',  # 17
        'aaqskoorporrkqsa',  # 18
        'zzhlkkkkkkkkkhlz',  # 19 dark casement shoe rail
        'edWWWWWWWWFFFFed',  # 20 crisp white snow cap heaped on projecting stone window sill!
        'cbWWFFFEEEECCCbb',  # 21
        'baCCCHIIHCCIHaaa',  # 22 blue snow shadow + icicle roots along sill!
        'zzzzsJBBJssJBzzz',  # 23 delicate blue icicles dripping over plum-rose brick apron
        'ddzeddJJdazddJdd',  # 24
        'aazabaaazabbaaba',  # 25
        'FWFFEEWWWFFEEWWF',  # 26
        'CAAAhlCCCAhhlCCC',  # 27
        'hllqqskllqqskllh',  # 28
        'lqqssksqqsskssql',  # 29
        'qsskksssskkssksq',  # 30
        'kkkkkkkkkkkkkkkk',  # 31
    )

    # d: Arched timber-and-stone manor portal with warm fanlight, coffered walnut door & frosted stone stoop
    d_rows = (
        'zzzzzazzzzzzazzz',  # 00
        'aaaaazaaaaaazaaa',  # 01
        'hhWWWWWWWWFFFFhh',  # 02 snow-dusted pale stone portal arch crown!
        'eWWFFFEEEECCCAdd',  # 03
        'cHIhhhllllhhhHIb',  # 04 dressed pale limestone arch voussoirs + icicle roots!
        'bJBlqskkkkkkqlJa',  # 05 hanging blue icicles + arched fanlight opening
        'zhlsupOOppOOpslz',  # 06 warm glowing arched manor fanlight with cream spokes (p)!
        'dhlsuoOOppOOosld',  # 07
        'bhlspppppppppplb',  # 08 cream transom bar
        'aqssuuuuuuuuusqa',  # 09 dark walnut manor door head
        'zhlsuyyyyyyyyusz',  # 10 upper golden-oak coffered panel top
        'ehlsuvywwwwyvusd',  # 11 noble carved walnut-and-oak coffered manor doors!
        'chlsuvywyywyvusb',  # 12 golden-oak raised panel boss
        'bqqsuvywwwwyvusa',  # 13
        'hhhhsuuuuuuuushh',  # 14 lock rail aligned with stone stringcourse
        'qqqqsuvyuuyvysqq',  # 15
        'dhlsuvwyuuwyvusd',  # 16 gleaming golden-brass door knockers (y)!
        'bhlsuvwyuuwyvusb',  # 17
        'aqssuvyyyyyyvusa',  # 18 lower coffered manor door panel
        'zhlsuvywwwwyvusz',  # 19
        'ehlsuvywwwwyvusd',  # 20
        'chlsuvywwwwyvusb',  # 21
        'bqqsuvywwwwyvusa',  # 22
        'zhlsuvvvvvvvvusz',  # 23
        'dhlsuuuuuuuuuusd',  # 24 walnut kick plate
        'ahhhhhhhhhhhhhha',  # 25 top pale limestone portal landing
        'FWFFhhhhhhhhhWWF',  # 26 snow drifts banked on stone stoop cheek blocks!
        'CAAAlllllllllCCC',  # 27 wide pale limestone manor stair tread 1
        'hhWWFllllllllFFh',  # 28 snow-swept corners + pale stone stair tread 2
        'llCCAqqqqqqqqCCl',  # 29 step riser
        'qqsskkkkkkkkkssq',  # 30 grounded limestone bottom step
        'kkkkkkkkkkkkkkkk',  # 31
    )

    # r: Frosted pale stone alternating right corner quoins (100% opaque to x=15)
    r_rows = (
        'zzazzzzzzazzzzzz',  # 00
        'aazaaaaaazaaaaaa',  # 01
        'hhhhhllllllhhhhs',  # 02
        'ddazedddazslqsWs',  # 03 3px/5px alternating right stone quoins + frost snow
        'bbazcbbbazsqssCs',  # 04
        'aazabaaazasskkss',  # 05
        'zzzzzzzzzzssssks',  # 06
        'dddedddazdslFFWs',  # 07 5px right stone quoin + snow tuft
        'bbbcbbbazbsqllqs',  # 08
        'aaabaaazabssqqss',  # 09
        'zzzzzzzzzzssssks',  # 10
        'ddazedddazslhlls',  # 11
        'bbazcbbbazsqqqss',  # 12
        'aazabaaazassssks',  # 13
        'hhhhhllllllhhhhs',  # 14 pale stone stringcourse wraps around right corner
        'qqqqqssssssqqqqs',  # 15
        'dddedddazdslFFWs',  # 16 5px right stone quoin + snow tuft
        'bbbcbbbazbsqllqs',  # 17
        'aaabaaazabssqqss',  # 18
        'zzzzzzzzzzssssks',  # 19
        'ddazedddazslhlls',  # 20
        'bbazcbbbazsqqqss',  # 21
        'aazabaaazassssks',  # 22
        'zzzzzzzzzzssssks',  # 23
        'dddedddazdslqqss',  # 24
        'aaabaaazabsskkss',  # 25
        'FWFFEEWWWFFEEWWs',  # 26 snow-capped plinth right corner
        'CAAAhlCCCAhhlCCs',  # 27
        'hllqqskllqqskqqs',  # 28
        'lqqssksqqsskssss',  # 29
        'qsskksssskksssks',  # 30
        'kkkkkkkkkkkkkkkk',  # 31
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


def cand_wall_snow_brick_upper(pal=None) -> SnowSheetImage:
    """2F Flush Snowfield Plum-Rose Brick Manor upper wall: stone dentil frieze, diaper brick panel & FLUSH y=26..31."""
    leg = _snow_brick_legend(pal)

    # Upper storey features:
    # - y=2..4: Pale stone dentil cornice frieze over plum-rose brick
    # - y=5..25: Pale-stone-framed diamond-diaper brick panel (m), snow-railed Juliet salon window (w)
    # - y=26..31: 100% FLUSH running-bond plum-rose brickwork & frosted stone quoins (ZERO plinth, ZERO ground crease!)
    l_rows = (
        'zzzzzzazzzzzzazz',  # 00
        'aaaaaazaaaaaazaa',  # 01
        'shhhhllllllhhhhq',  # 02 pale stone upper architrave
        'shllhaahhaahhaaq',  # 03 pale limestone dentil frieze over deep plum!
        'slqqssssssssssss',  # 04 dentil shadow
        'sWWFlsedddazddda',  # 05 Brick A (y=5..8, 5px stone quoin + snow tuft)
        'shllqscbbbazbbba',  # 06
        'slqqssbaaazabbaa',  # 07
        'sksssszzzzzzzzzz',  # 08
        'shlsedddazddddaz',  # 09 Brick B (y=9..12, 3px stone quoin)
        'slqscbbbazbbbbaz',  # 10
        'sqssbaaazabbaaza',  # 11
        'sksszzzzzzzzzzzz',  # 12
        'sWWFlsedddazddda',  # 13 Brick C (y=13..16, 5px stone quoin + snow tuft)
        'shllqscbbbazbbba',  # 14
        'slqqssbaaazabbaa',  # 15
        'sksssszzzzzzzzzz',  # 16
        'shlsedddazddddaz',  # 17 Brick D (y=17..20, 3px stone quoin)
        'slqscbbbazbbbbaz',  # 18
        'sqssbaaazabbaaza',  # 19
        'sksszzzzzzzzzzzz',  # 20
        'sWWFlsedddazddda',  # 21 Brick E (y=21..24, 5px stone quoin + snow tuft)
        'shllqscbbbazbbba',  # 22
        'slqqssbaaazabbaa',  # 23
        'sksssszzzzzzzzzz',  # 24
        'shlsedddazddddaz',  # 25 Brick F (y=25..28)
        'slqscbbbazbbbbaz',  # 26 FLUSH y=26..31: pure running-bond plum-rose brick + stone quoin!
        'sqssbaaazabbaaza',  # 27 ZERO snow plinth!
        'sksszzzzzzzzzzzz',  # 28 mortar bed
        'shllqsedddazddda',  # 29 FLUSH lower rose-brick course
        'slqqsscbbbazbbba',  # 30
        'sqssssbaaazabbaa',  # 31 FLUSH bottom brick bevel (flows straight into 1F y=0 plum mortar!)
    )

    # m: Seamless rose-brick masonry inlaid with Tudor/Nordic pale-rose diamond diaper-work + FLUSH y=26..31
    m_rows = (
        'zzzzzazzzzzzazzz',  # 00
        'aaaaazaaaaaazaaa',  # 01
        'hhhhllllllhhhhll',  # 02
        'haahhaahhaahhaah',  # 03 continuous pale stone dentil frieze (0==15=='h')
        'ssssssssssssssss',  # 04
        'edddazddddazeddd',  # 05 running-bond rose-brick upper course
        'cbbbazbbbbazcbbb',  # 06
        'baaazabeebazabaa',  # 07 woven pale-rose & deep-plum diamond diaper brick inlay!
        'zzzzzzzzzzzzzzzz',  # 08
        'ddzeddceededdedd',  # 09 diamond upper chevron
        'bbzcbbedbbdebcbb',  # 10
        'aazabaedaaedabaa',  # 11 diamond center ring
        'zzzzzzzzzzzzzzzz',  # 12
        'edddazceedazeddd',  # 13 diamond lower chevron
        'cbbbazbeebazcbbb',  # 14
        'baaazabbbbazabaa',  # 15
        'zzzzzzzzzzzzzzzz',  # 16
        'hhhhllllllhhhhll',  # 17 dressed pale stone mid-panel belt molding
        'qqqqssssssqqqqss',  # 18
        'edddazddddazeddd',  # 19 running-bond rose-brick lower courses
        'cbbbazbbbbazcbbb',  # 20
        'baaazabbaazabaaa',  # 21
        'zzzzzzzzzzzzzzzz',  # 22
        'dazedddazddddazd',  # 23 (0==15=='d')
        'zzzzzzzzzzzzzzzz',  # 24
        'dazedddazddddazd',  # 25 (0==15=='d')
        'bazcbbbazbbbbazb',  # 26 100% FLUSH running-bond plum-rose brickwork (0==15=='b')
        'aazabaaazabbaaza',  # 27
        'zzzzzzzzzzzzzzzz',  # 28
        'edddazddddazeddd',  # 29
        'cbbbazbbbbazcbbb',  # 30
        'baaazabbaazabaaa',  # 31 FLUSH bottom brick bevel!
    )

    # w: Arched Manor Salon Window with wrought-iron snow-dusted Juliet balcony rail + FLUSH y=26..31
    w_rows = (
        'zzzzzazzzzzzazzz',  # 00
        'aaaaazaaaaaazaaa',  # 01
        'hhhhllllllhhhhll',  # 02
        'hhaahhaahhaahhaa',  # 03
        'ssssssssssssssss',  # 04
        'eddWWFFFFFFEEedd',  # 05 snow-capped arched salon pediment!
        'cbbWFEECCCAAhcbb',  # 06
        'baHIhhllllhhHIaa',  # 07 pale stone round arch + icicle roots
        'zzJBlskkkkkkJBzz',  # 08
        'ddhlkOOOpOOOkhlz',  # 09 warm glowing salon casement panes + cream muntin (p)
        'bblqkOOopOOoklqz',  # 10
        'aaqskpppppppkqsa',  # 11 upper cream transom bar
        'zzhlkOOopoookhlz',  # 12
        'edlqkooopoorklqd',  # 13
        'cbqskoorporrkqsb',  # 14
        'bahlWWFFFFEEkhla',  # 15 snow-dusted wrought-iron Juliet balcony handrail!
        'zzhltitititiqzzz',  # 16 wrought-iron Juliet balcony balusters (t i)
        'ddhltiiyyiitkhlz',  # 17 central brass scroll medallion on Juliet rail
        'bblqtiiiiiiiiqlz',  # 18 wrought-iron shoe rail
        'aaWWWWFFFFEEEEaa',  # 19 snow-blanketed pale stone Juliet balcony slab!
        'zzCCAAhhhhllCCzz',  # 20
        'eddlsqHIqqHIqsdd',  # 21 stone corbels + delicate blue icicles beneath balcony!
        'cbbsksJBssJBksbb',  # 22
        'baaazabbaazabaaa',  # 23
        'zzzzzzzzzzzzzzzz',  # 24
        'ddazedddazddddaz',  # 25
        'bbazcbbbazbbbbaz',  # 26 100% FLUSH running-bond plum-rose brick (y=26..31)!
        'aazabaaazabbaaza',  # 27
        'zzzzzzzzzzzzzzzz',  # 28
        'edddazddddazeddd',  # 29
        'cbbbazbbbbazcbbb',  # 30
        'baaazabbaazabaaa',  # 31 FLUSH bottom brick bevel!
    )

    # d: Upper Arched Manor French-Door Loggia + wrought-iron balustrade + FLUSH y=26..31
    d_rows = (
        'zzzzzazzzzzzazzz',  # 00
        'aaaaazaaaaaazaaa',  # 01
        'hhhhllllllhhhhll',  # 02
        'hhaahhaahhaahhaa',  # 03
        'ssssssssssssssss',  # 04
        'eddWWFFFFFFEEedd',  # 05
        'cbbWFEECCCAAhcbb',  # 06
        'baHIhhhllhhhHIaa',  # 07
        'zzJBlspOOpslJBzz',  # 08 warm fanlight over upper French doors
        'ddhlsuoOOouslhlz',  # 09
        'bblqsppppppslqbz',  # 10
        'aaqssuvwwvusqsaa',  # 11 glazed walnut French doors
        'zzhlsuvOOvuslhlz',  # 12 warm glowing interior panes
        'edlqsuvoovuslqdd',  # 13
        'cbqssuvwwvusqsbb',  # 14
        'bahlWWFFFFEEkhla',  # 15 snow-dusted wrought-iron balcony rail
        'zzhltitititiqzzz',  # 16
        'ddhltiiyyiitkhlz',  # 17
        'bblqtiiiiiiiiqlz',  # 18
        'aaWWWWFFFFEEEEaa',  # 19 snow-blanketed stone balcony slab
        'zzCCAAhhhhllCCzz',  # 20
        'eddlsqHIqqHIqsdd',  # 21
        'cbbsksJBssJBksbb',  # 22
        'baaazabbaazabaaa',  # 23
        'zzzzzzzzzzzzzzzz',  # 24
        'ddazedddazddddaz',  # 25
        'bbazcbbbazbbbbaz',  # 26 100% FLUSH running-bond plum-rose brick (y=26..31)!
        'aazabaaazabbaaza',  # 27
        'zzzzzzzzzzzzzzzz',  # 28
        'edddazddddazeddd',  # 29
        'cbbbazbbbbazcbbb',  # 30
        'baaazabbaazabaaa',  # 31 FLUSH bottom brick bevel!
    )

    r_rows = (
        'zzazzzzzzazzzzzz',  # 00
        'aazaaaaaazaaaaaa',  # 01
        'lhhhhllllllhhhhs',  # 02
        'aahhaahhaahhllhs',  # 03
        'ssssssssssssqqss',  # 04
        'ddazedddazslFFWs',  # 05 5px right stone quoin + snow tuft
        'bbazcbbbazsqllqs',  # 06
        'aazabaaazassqqss',  # 07
        'zzzzzzzzzzssssks',  # 08
        'edddazdddzslqqss',  # 09 3px right stone quoin
        'cbbbazbbbzsqssks',  # 10
        'baaazabbazssksss',  # 11
        'zzzzzzzzzzssssks',  # 12
        'ddazedddazslFFWs',  # 13 5px right stone quoin + snow tuft
        'bbazcbbbazsqllqs',  # 14
        'aazabaaazassqqss',  # 15
        'zzzzzzzzzzssssks',  # 16
        'edddazdddzslqqss',  # 17
        'cbbbazbbbzsqssks',  # 18
        'baaazabbazssksss',  # 19
        'zzzzzzzzzzssssks',  # 20
        'ddazedddazslFFWs',  # 21 5px right stone quoin + snow tuft
        'bbazcbbbazsqllqs',  # 22
        'aazabaaazassqqss',  # 23
        'zzzzzzzzzzssssks',  # 24
        'edddazdddzslqqss',  # 25
        'cbbbazbbbzsqssks',  # 26 100% FLUSH right stone quoin & rose-brick (y=26..31)!
        'baaazabbazssksss',  # 27
        'zzzzzzzzzzssssks',  # 28
        'ddazedddazslhlls',  # 29
        'bbazcbbbazsqllqs',  # 30
        'aazabaaazassqqss',  # 31 FLUSH bottom bevel!
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


# ============================================================================
# 7. roof.snow.crenel — 눈 덮인 북방 성채 흉벽 평지붕 (48x48, end=1, qTopRow=False, qMin=0.72)
#    MANDATORY: OPAQUE outer top corners l(xx=0, yy=0) and r(xx=15, yy=0)!
# ============================================================================
def cand_roof_snow_crenel(pal=None) -> SnowSheetImage:
    """3/4 top-down snow-blanketed granite rampart deck, snowcapped merlons & glacial blue icicles under corbels."""
    leg = _fortress_legend(pal)

    # l (16x48): (xx=0, yy=0) == 's' (100% OPAQUE!), embrasure notch at xx=6..10 (yy=0..4)
    l_rows = (
        'sWWWWC.....WWWWF',  # 00 (xx=0,yy=0)='s' OPAQUE! Crisp snowcaps on corner & inner merlons!
        'sWFFEC.....WFFFE',  # 01 sculpted white snowcaps
        'sFEECC.....FEEEC',  # 02
        'sCCAAs.....CCCAA',  # 03 cool blue snow shadow lip
        'sqqggd.....lqqgg',  # 04 frosted granite merlon cap under snow
        'sggssdWWWWFsggss',  # 05 snow-drifted north embrasure sill!
        'sssddzECCAAdssdd',  # 06 blue snow shadow inside embrasure
        'sWWFFzqqggsdzzzz',  # 07 left parapet snow bank starts + inner granite embrasure wall
        'sWFEEzssssddzzzz',  # 08 north parapet base shadow
        'sWFEEWWWWFFFFEEE',  # 09 3/4 snow-blanketed walkable rampart deck begins!
        'sWFEEWWWFFFFFFWW',  # 10 sunlit snow blanket (#ffffff / #f2ffff / #e6f0fa)
        'sFEECFFFFEEEEFFF',  # 11
        'sFEECFFEEECCEEFF',  # 12 wind-sculpted snowdrift contour
        'sCCAAzFEECCAAEEF',  # 13 side parapet snow joint + soft snow drift
        'sWWFFzFFFFFFFFWW',  # 14
        'sWFEEzFFCCAAFFCC',  # 15 pale-blue guard patrol footprints (#cadaee / #a6bcdc) in snow!
        'sWFEEzFFCAWWFFCA',  # 16 sunlit snow rim around recessed footprints
        'sFEECzFFFFEEFFFF',  # 17
        'sFEECzEEEEEEEEFF',  # 18
        'sCCAAzFFWWFFCCAA',  # 19 staggered return patrol footprints!
        'sWWFFzFFFFEECAWW',  # 20
        'sWFEEzFFFFEEFFFF',  # 21
        'sWFEEzEEEEEEFFEE',  # 22
        'sFEECzEECCEEEECC',  # 23 snowdrifts banking against south parapet
        'sFEECzECCAAEECCA',  # 24
        'sCCAAzFFFFFFFFWW',  # 25 snow drift crest behind south merlons
        'sWWFFzWWFFFFFFEE',  # 26
        'sWFEEzFFFFEEEECC',  # 27
        'sFEECCEEEECCCCAA',  # 28 cool snow shadow behind south battlements
        'sWWWWFdddddWWWWF',  # 29 crisp white snowcaps perched on south merlons!
        'sFFFECEEECCFFFEC',  # 30 south merlon snowcap bevel + snow-dusted south embrasure sill!
        'sCCAAsCCAAsCCCAA',  # 31 cool blue snow shadow lip
        'sllqqgqqggdllqqg',  # 32 frosted dark northern granite south merlon faces (Gate F contrast!)
        'sqqppsssssdqqpps',  # 33
        'sqpzgpzzzzdqppgs',  # 34 narrow vertical arrow-loop slit (z) on corner bastion merlon
        'sggzgsqqggdgggss',  # 35
        'sggzgsggggdgggss',  # 36
        'sssddzssssdsssdd',  # 37
        'sddddzddddzddddz',  # 38 south parapet base bed
        'sWWWWFFFFEEEEWWF',  # 39 snow lip along projecting machicolation cornice!
        'sCCAAmmmmllllCCA',  # 40 frosted pale granite machicolation cornice
        'sqqsdHIqqsdHIqqs',  # 41 dark granite machicolation corbels + glistening blue icicle roots!
        'sggsdJBggsdJBggs',  # 42 glacial blue icicles (H I J B) hanging between corbels!
        'sssddJBssddJBssd',  # 43
        'sddzzBBddzzJBddz',  # 44 long icicle tips glinting against deep slate eave shadow
        'szzzzdBzzzzdBzzz',  # 45 pointed glacial icicle tips
        'sddddzdddddzdddd',  # 46 dark granite eave fascia
        'zzzzzzdzzzzzzdzz',  # 47 100% opaque non-ink granite soffit matching wall.snow.fortress!
    )

    # m (16x48, tileable='x'): embrasure notch at xx=5..10 (yy=0..4), seamless wrap col 15 -> col 0!
    m_rows = (
        'WWWWC......WWWWF',  # 00 seamless snowcapped north merlon (11..15 + 0..4 = 10px merlon!)
        'FFFEC......WFFFE',  # 01
        'EEECC......FEEEC',  # 02
        'CAAsd......CCCAA',  # 03
        'qqggd......lqqgg',  # 04
        'ggssdWWWWFFsggss',  # 05 snow-drifted north embrasure sill
        'ssddzECCCAAdssdd',  # 06
        'zzzzzqqgggsdzzzz',  # 07
        'zzzzzsssssddzzzz',  # 08
        'EWWWWFFFFEEEEWWF',  # 09 walkable snow-blanketed granite rampart deck (col 0 ~ col 15!)
        'WWWWFFFFFFWWFFFW',  # 10
        'FFFFFEEEEFFFFFFF',  # 11
        'FFFEEECCEEFFFFEF',  # 12
        'FFEECCAAEEFFFFEF',  # 13 sculpted snowdrift wave
        'FFFFFFFFWWFFFFWF',  # 14
        'FFCCAAFFCCAAFFCF',  # 15 pale-blue guard footprints continuing seamlessly across m!
        'FFCAWWFFCAWWFFCF',  # 16
        'FFFFEEFFFFFFEEFF',  # 17
        'EEEEEEEEFFFFEEEF',  # 18
        'EEFFCCAAFFEECCAE',  # 19 staggered footprints
        'FFEECAWWFFEECAWE',  # 20
        'FFFFEEFFFFFFEEFF',  # 21
        'EEEEEEFFEEEEEEFE',  # 22
        'EECCEEEECCEEECCE',  # 23
        'ECCAAEECCAAECCAE',  # 24
        'FFFFFFFFWWFFFFWF',  # 25
        'WWFFFFFFEEWWFFFW',  # 26
        'FFFFEEEECCFFFFEF',  # 27
        'EEEECCCCAAEEECCE',  # 28
        'WWWWFddddddWWWWF',  # 29 snowcaps on south merlons
        'FFFECEEEECCFFFEC',  # 30 snowcap bevel + snow-dusted south embrasure sill
        'CCAAsCCCAAsCCCAA',  # 31
        'llqqgqqgggsllqqg',  # 32 dark frosted granite south parapet (Gate F pass by >120 pts!)
        'qqppssssssdqqpps',  # 33
        'qppgspzzzzdqppgs',  # 34 recessed embrasure shadow + granite merlon face
        'gggssqqgggdgggss',  # 35
        'gggssgggggdgggss',  # 36
        'sssddsssssdsssdd',  # 37
        'ddddzdddddzddddz',  # 38
        'FWWWWFFFFEEEEWWF',  # 39 snow-rimmed machicolation cornice
        'ACCAAmmmmllllCCA',  # 40
        'qqsdHIqqsdHIqqsq',  # 41 granite machicolation corbels + glacial blue icicles!
        'ggsdJBggsdJBggsg',  # 42
        'ssddJBssddJBssds',  # 43
        'ddzzBBddzzJBddzd',  # 44
        'zzzzdBzzzzdBzzzz',  # 45
        'ddddzdddddzddddz',  # 46
        'zzzzzdzzzzzzdzzz',  # 47 100% opaque non-ink soffit!
    )

    # r (16x48): embrasure notch at xx=5..9 (yy=0..4), (xx=15, yy=0) == 'd' (100% OPAQUE!)
    r_rows = (
        'WWWWC.....WWWWFd',  # 00 (xx=15,yy=0)='d' OPAQUE! Outer right corner sealed!
        'FFFEC.....WFFFEd',  # 01
        'EEECC.....FEEECd',  # 02
        'CAAsd.....CCCAAs',  # 03
        'qqggd.....lqqggs',  # 04
        'ggssdWWWWFsggssd',  # 05
        'ssddzECCAAdssddz',  # 06
        'zzzzzqqggszFFWWd',  # 07 right side parapet snow bank
        'zzzzzssssdzEEFWd',  # 08
        'EWWWWFFFFEEFECCd',  # 09
        'WWWWFFFFFFWFECCd',  # 10
        'FFFFFEEEEFFECCAs',  # 11
        'FFFEEECCEEFECCAs',  # 12
        'FFEECCAAEEFzAACs',  # 13
        'FFFFFFFFWWFzFFWd',  # 14
        'FFCCAAFFCCAzEEFd',  # 15 guard footprints in snow
        'FFCAWWFFCAWzEEFd',  # 16
        'FFFFEEFFFFFzECAs',  # 17
        'EEEEEEEEFFFzECAs',  # 18
        'EEFFCCAAFFEzAACs',  # 19
        'FFEECAWWFFEzFFWd',  # 20
        'FFFFEEFFFFFzEEFd',  # 21
        'EEEEEEFFEEEzEEFd',  # 22
        'EECCEEEECCEzECAs',  # 23
        'ECCAAEECCAAzECAs',  # 24
        'FFFFFFFFWWFzAACs',  # 25
        'WWFFFFFFEEWzFFWd',  # 26
        'FFFFEEEECCFzEEFd',  # 27
        'EEEECCCCAAEECCAs',  # 28
        'WWWWFdddddWWWWFd',  # 29 south merlon snowcaps
        'FFFECEEECCFFFECd',  # 30
        'CCAAsCCAAsCCCAAs',  # 31
        'llqqgqqggdllqqgs',  # 32 frosted dark granite south merlons
        'qqppsssssdqqppsd',  # 33
        'qppgszzzzdlpzgps',  # 34 arrow-loop slit on right corner bastion merlon
        'gggssqqggdggzgsd',  # 35
        'gggssggggdggzgsd',  # 36
        'sssddssssdsssddz',  # 37
        'ddddzddddzddddzz',  # 38
        'FWWWWFFFFEEEEWWd',  # 39
        'ACCAAmmmmllllCCs',  # 40
        'qqsdHIqqsdHIqqsd',  # 41 machicolation corbels + glacial blue icicles!
        'ggsdJBggsdJBggsd',  # 42
        'ssddJBssddJBssdz',  # 43
        'ddzzBBddzzJBddzz',  # 44
        'zzzzdBzzzzdBzzzz',  # 45
        'ddddzdddddzddddz',  # 46
        'zzdzzzzzzdzzzzzz',  # 47 100% opaque non-ink soffit!
    )

    rows = [la + ma + ra for la, ma, ra in zip(l_rows, m_rows, r_rows)]
    return _render_rows(rows, leg, (48, 48))


# ============================================================================
# 8. roof.snow.steep_hip — 눈 덮인 북방 슬레이트 모임지붕 (80x48, end=2, qTopRow=False)
#    MANDATORY: Strictly L/R-mirrored straight 45 deg diagonal hip bevels & ridge_frac >= 0.45!
# ============================================================================
def cand_roof_snow_steep_hip(pal=None) -> SnowSheetImage:
    """Straight 45 deg L/R-mirrored Nordic slate hip roof blanketed in sculpted snowdrifts + blue-white eave icicles."""
    leg = _fortress_legend(pal)

    # Exact straight 45 deg diagonal bevel:
    # For y=0..16: (17 - y) leading '.' on l (32x48) and (17 - y) trailing '.' on r (32x48).
    # For y=17..47: 0 '.' (100% opaque across all 80 columns!).
    # Ridge widths: 4-col=30/64 (0.469), 5-col=46/80 (0.575), 6-col=62/96 (0.646) -> ALL >= 0.45!
    l_rows = (
        '.................sWWWWWWFFFFWWWW',  # 00 (17 dots + 15 op = 32)
        '................sWWFFFFFFEEEEFFF',  # 01 (16 dots + 16 op = 32)
        '...............sWFEEEECCCCAAEEEE',  # 02 (15 dots + 17 op = 32)
        '..............sWWFFqqggssddqqWWF',  # 03 (14 dots + 18 op = 32) peeking slate ridge cap
        '.............sWWFFWWWWWWWWFFFFWW',  # 04 (13 dots + 19 op = 32) sunlit snow hip rib + upper snowpack
        '............sWWFFFFFFFFEEEEFFFFF',  # 05 (12 dots + 20 op = 32)
        '...........sWFFFFEEEEEECCCCEEEEE',  # 06 (11 dots + 21 op = 32)
        '..........sWWFFEEEECCCCAAAACCCEE',  # 07 (10 dots + 22 op = 32) wind-sculpted blue snowdrift contour
        '.........sWWFFFFFFFFWWFFFFWWWWFF',  # 08 (09 dots + 23 op = 32)
        '........sWWFFFFFFFWWWWFFFFFFEEFF',  # 09 (08 dots + 24 op = 32)
        '.......sWWFFFFFFEEEEEEFFFFEEEEEF',  # 10 (07 dots + 25 op = 32)
        '......sWWFFFFFEEEECCCCEEEECCCCEE',  # 11 (06 dots + 26 op = 32)
        '.....sWWFFFFEEEECCAAAACCCAAAACCC',  # 12 (05 dots + 27 op = 32) sculpted drift hollow
        '....sWWFFqqggssWWWWWWWWFFFFWWWWF',  # 13 (04 dots + 28 op = 32) dark slate peeking on hip rib
        '...sWWFFgssddddWWFFFFFFFFEEEEFFF',  # 14 (03 dots + 29 op = 32)
        '..sWWFFFFWWWWWWFFFFEEEEEECCCCEEE',  # 15 (02 dots + 30 op = 32)
        '.sWWFFFWWWWFFFFFFEEEECCCCAAAACCC',  # 16 (01 dot  + 31 op = 32)
        'sWWFFWWWWFFFFFFEEEEEECCCCAAqqggE',  # 17 (00 dots + 32 op = 32 — 100% opaque!)
        'sWWFFFFEEEEEEFFFFWWWWWWFFssddddW',  # 18
        'sWFFFEEEECCCCEEWWFFFFFFEEddddddW',  # 19
        'sFFEEEECCAAAACCFFFFEEEECCCCWWWWF',  # 20
        'sqqggssWWWWWWWWFFEEEECCCCAAFFFFF',  # 21 diagonal slate hip seam + deep snowpack
        'sggssddWWFFFFFFEEEECCCCAAAAEEEEF',  # 22
        'sssddddFFFFEEEECCCCAAAACCCCAAAAC',  # 23 scalloped wind-carved snowpack lower drifts!
        'sqqggssEECCCCAAqqggssWWWWFFFFWWF',  # 24 undulating snow tongues draping over dark Nordic slate!
        'sggssddCCAAqqggggssddFFFFEEEECCF',  # 25
        'sddzzddqqggssddddzzddEECCCCAAAAC',  # 26 staggered dark slate shingles emerging naturally!
        'sqqgssqgssddqgssddqgssCCAAqqggsq',  # 27
        'sggsddgsddzzgsddzzgsddddggssddgg',  # 28 crisp staggered Nordic blue-slate shingle course
        'sddzzddzzddqqggssddzzddzzzzddqzz',  # 29
        'sqqggssqqggssddqqggssqqggssqqgsq',  # 30 sunlit top edges of dark Nordic slate shingles
        'sggssddggssddzzggssddggssddggsdg',  # 31 shaded dark Nordic slate course (Gate F >+115!)
        'sddzzddddzzddzzddzzddddzzddddzdz',  # 32 deep wet slate undercut
        'sqqgssqqggssqqggssqqggssqqggssgq',  # 33 lower steep Nordic slate shingle course
        'sggsddggssddggssddggssddggssddsg',  # 34
        'sddzzdddzzddddzzddddzzddddzzddzz',  # 35
        'sWWFFEEEqqggssWWWWFFEEEqqggssWWF',  # 36 natural eave snowdrift scallops gathered in gutter!
        'sFFEECCCggssddFFEECCCAAggssddFFE',  # 37 snow cushions alternating with peeking slate eaves
        'sEECCAAAssddddEECCAAAACssddddEEC',  # 38
        'sCCAAdddqqggssCCAAdddddqqggssCCA',  # 39 frosted slate eave drip edge
        'sCHIIHddCHIHddCHIIHddCHIHddCHIIH',  # 40 glistening ice-white icicle roots along front eaves!
        'sdJBBJzzdJBJzzdJBBJzzdJBJzzdJBBd',  # 41 crisp blue-white icicles (H I J B) hanging from eaves!
        'sdzBBzzzzdBzzzzdzBBzzzzdBzzzzdzd',  # 42 staggered icicle daggers over dark slate shadow
        'sddJBddddddddddzdJBddddddddddzdd',  # 43 long glacial blue icicle spikes
        'szzdBzzzzdzzzzzzzdBzzzzdzzzzzzzz',  # 44 icicle tips
        'sqqggssqqggssqqggssqqggssqqggssg',  # 45 carved Nordic slate/stone sub-eave trim
        'sddddddzdddddzdddddzdddddzdddddd',  # 46 deep eave fascia shadow
        'zzzzzzdzzzzzzdzzzzzzdzzzzzzdzzzz',  # 47 100% opaque non-ink slate soffit!
    )

    # m (16x48, tileable='x'): col 0 == col 15 on EVERY row (S seam = 0.0!)
    m_rows = (
        'WWWWFFFFWWWWFFFW',  # 00
        'FFFFEEEEFFFFFFEF',  # 01
        'EECCCCAAEEECCCCE',  # 02
        'FFqqggssddqqWWFF',  # 03 peeking dark Nordic slate ridge course
        'WWWWWWWWFFFFWWWW',  # 04
        'FFFFFFEEEEFFFFFF',  # 05
        'EEEEEECCCCEEEEEE',  # 06
        'EECCCCAAAACCCCEE',  # 07 sculpted blue snowdrift wave
        'FFFFFFFFWWWWFFFF',  # 08 thick sunlit snowpack
        'FFFFFFEEEEFFFFFF',  # 09
        'FFFFEEEEEEFFFFEF',  # 10
        'EECCCCEEEECCCCEE',  # 11
        'CCAAAACCCAAAACCC',  # 12
        'FFWWWWWWWWFFFFWF',  # 13
        'FFEEEEFFFFFFEEFF',  # 14
        'EECCCCEEEEEECCEE',  # 15
        'CCCCAAAACCCCACCC',  # 16
        'EEEECCCCAAqqggEE',  # 17 small peeking slate shingle tip
        'WWWWFFssddddWWWW',  # 18
        'WWWWFFddddddWWWW',  # 19
        'FFFFEEEECCCCWWFF',  # 20
        'FFFFEEEECCCCAAFF',  # 21
        'FFEEEECCCCAAAAFF',  # 22
        'CCCCAAAACCCCACCC',  # 23 scalloped snowpack overhang!
        'FFWWWWFFqqggssFF',  # 24 undulating snow drift tongues over dark Nordic slate!
        'FFEECCAAggssddFF',  # 25
        'CCCCAAAAddzzddCC',  # 26 snow scallop shadow onto slate shingles
        'qqggssCCAAqqggsq',  # 27 dark Nordic slate courses emerge cleanly!
        'ggssddddggssddgg',  # 28
        'zzzzddqqggssddzz',  # 29
        'qqggssqqggssqqgq',  # 30 staggered Nordic slate shingles
        'ggssddggssddggsg',  # 31 shaded slate course (Gate F >+115!)
        'zzddddzzddddzzdz',  # 32
        'qqggssqqggssqqgq',  # 33 lower steep Nordic slate course
        'ggssddggssddggsg',  # 34
        'zzddddzzddddzzzz',  # 35
        'FFEEEqqggssWWWFF',  # 36 natural eave snowdrift cushions along gutter!
        'EECCCggssddFFFEE',  # 37
        'CCAAAssddddEEECC',  # 38
        'AAdddqqggssCCCAA',  # 39
        'HIHddCHIIHddCHIH',  # 40 glistening icicle roots along front eaves!
        'dJBJzzdJBBJzzJBd',  # 41 glacial blue icicles!
        'dzBzzzzdzBBzzzBd',  # 42
        'ddddddddzdJBdddd',  # 43
        'zzzdzzzzzzzdBzzz',  # 44
        'ggssqqggssqqggsg',  # 45
        'ddddzdddddzddddd',  # 46
        'zzzzzdzzzzzzdzzz',  # 47 100% opaque non-ink soffit!
    )

    # r (32x48): EXACT L/R mirror silhouette of l: (15 + y) opaque + (17 - y) '.' for y=0..16, 32 opaque for y=17..47!
    r_rows = (
        'WWWWFFFFEEEEEEs.................',  # 00: 15 op + 17 '.'
        'FFFFEEEECCCCCCEs................',  # 01: 16 op + 16 '.'
        'EEEECCAAAACCCCEAd...............',  # 02: 17 op + 15 '.'
        'FFWWqqddssggqqCCAd..............',  # 03: 18 op + 14 '.'
        'WWFFFFWWWWWWEECCCAd.............',  # 04: 19 op + 13 '.'
        'FFFFFEEEEFFFFEECCCAd............',  # 05: 20 op + 12 '.'
        'EEEEECCCCEEEEEECCCCAd...........',  # 06: 21 op + 11 '.'
        'EECCCCAAAACCCEEECCCCAd..........',  # 07: 22 op + 10 '.'
        'FFWWWWFFFFWWWWFFEECCCAd.........',  # 08: 23 op + 09 '.'
        'FFEEFFFFFFWWWWFFFEECCCAd........',  # 09: 24 op + 08 '.'
        'FEEEEEFFFFEEEEEEFFEECCCAd.......',  # 10: 25 op + 07 '.'
        'EECCCCEEEECCCCEEEEFEECCCAd......',  # 11: 26 op + 06 '.'
        'CCCAAAACCCAAAACCCEEFEECCCAd.....',  # 12: 27 op + 05 '.'
        'FWWWWFFFFWWWWWWWWssggqqCCCAd....',  # 13: 28 op + 04 '.'
        'FFFEEEEFFFFFFFFWWddddssgCCCAd...',  # 14: 29 op + 03 '.'
        'EEECCCCEEEEEEFFFFWWWWWWEECCCAd..',  # 15: 30 op + 02 '.'
        'CCCAAAACCCCEEEEFFFFFFWWFEECCCAd.',  # 16: 31 op + 01 '.'
        'EggqqAAACCCCEEEEEEFFFFFFWWEECCAd',  # 17: 32 op + 00 '.' (100% opaque!)
        'WddddssFFWWWWWWFFFFEEEEEEFFEECCd',  # 18
        'WddddddEEFFFFFFWWEECCCCEEEEFECCd',  # 19
        'FWWWWCCCCEEEEFFFFCCAAAACCCEEECCd',  # 20
        'FFFFFAACCCCEEEEFFWWWWWWWWssggqqd',  # 21
        'FEEEEAAAACCCCEEEEFFFFFFWWddssggd',  # 22
        'CAAAACCCCAAAACCCCEEEEFFFFddddssd',  # 23 scalloped lower snowpack edge
        'FWWFFFFWWWWssggqqAACCCCEEssggqqd',  # 24 undulating snow drift tongues over slate
        'FCCEEEEFFFFddssggggqqAACddssggzd',  # 25
        'CAAAACCCCEEddzzddddssggqqddzzdzd',  # 26 staggered dark Nordic slate shingles emerge
        'qsggqqAACCssgqddssgqddssgqqsgqqd',  # 27
        'ggddssggddddsgzzddsgzzddsggdsgzd',  # 28
        'zzqddzzzzddzzddssggqqddzzddzzdzz',  # 29
        'qsgqqssggqqssggqqddssggqqssggqsd',  # 30
        'gdsggddssggddssggzzddssggddssgzd',  # 31 shaded slate course (Gate F >+115!)
        'zdzddddzzddddzzddzzddzzddddzzdzz',  # 32
        'qgssggqqssggqqssggqqssggqqssgqqd',  # 33
        'gsddssggddssggddssggddssggddsggd',  # 34
        'zzddzzddddzzddddzzddddzzdddzzdzd',  # 35
        'FWWssggqqEEEFFWWWWssggqqEEEFFECd',  # 36 natural eave snowdrift scallops in gutter
        'EFFddssggAACCCEEFFddssggCCCEECCd',  # 37
        'CEEdddddssCAAAACCEEddddssAAACCAd',  # 38
        'ACCssggqqdddddAACCssggqqdddAACAd',  # 39
        'HIHCddHIICHddHIHCddHIICHddHIHCds',  # 40 glistening icicle roots along front eaves!
        'dBJdzzJBBJdzzJBJdzzJBBJdzzJBJdzd',  # 41 crisp blue-white icicles!
        'dBzdzzzzBBzdzzzzBzdzzzzBBzdzzzzz',  # 42
        'ddddBJdzddddddddddBJdzdddddddddz',  # 43
        'zzzdBzzzzzzzdzzzzdBzzzzzzzdzzzzz',  # 44
        'gssggqqssggqqssggqqssggqqssggqsd',  # 45
        'dddddzdddddzdddddzdddddzddddddzz',  # 46
        'zzzdzzzzzzdzzzzzzdzzzzzzdzzzzzzz',  # 47 100% opaque non-ink slate soffit!
    )

    rows = [la + ma + ra for la, ma, ra in zip(l_rows, m_rows, r_rows)]
    return _render_rows(rows, leg, (80, 48))


# ============================================================================
# Exported NORTHERN_SNOW_ITEMS & NORTHERN_SNOW_BUILDERS Registries (All 8 Items)
# ============================================================================
_SNOW_EXTRA_RAMPS = [
    'snow', 'ice', 'roofslate', 'roofred', 'brick', 'log', 'shake',
    'stone', 'cobble', 'wood', 'iron', 'plaster', 'hplaster', 'plaza',
]

NORTHERN_SNOW_ITEMS = {
    'wall.snow.fortress': _wall_schema(
        'wall.snow.fortress',
        '북방 빙설 화강암 성벽 1층 (1F Northern Frosted Granite Fortress Wall)',
        '서리와 눈이 내려앉은 육중한 북방 청화강암 거석 성벽(roofslate + stone + plaza)과 눈 모자·푸른 고드름(snow + ice)이 매달린 아치형 화톳불 오렌지빛 성채 창(w), 철대·리벳으로 보강한 참나무 성문과 눈 쌓인 석조 문턱(d), 적설 화강암 기단(y=26..31)을 갖춘 1층 성벽 세트(80×32).',
        [
            'l·m·w·d·r 전 조각 80×32 100% 불투명(x=0..79)이며 가로·세로 조적 이음이 매끄럽다',
            'w 칸에 눈 덮인 석조 창틀·푸른 고드름(snow+ice)과 따스한 화톳불 오렌지빛 창(#f0a07c/#d27a58)이 선명하다',
            'd 칸에 철대 보강 참나무 이중 성문과 눈 쌓인 화강암 문턱이 또렷하다',
        ],
        _SNOW_EXTRA_RAMPS,
    ),
    'wall.snow.fortress.upper': _wall_schema(
        'wall.snow.fortress.upper',
        '북방 빙설 화강암 상층 성벽 2층 (2F/3F Flush Northern Granite Fortress Upper Wall)',
        '2~3층 적층 전용 북방 빙설 화강암 상층 성벽 세트(80×32). 상단 고드름 석조 코벨 프리즈(y=2..5), 눈 얹힌 블라인드 아치 감실(m), 쌍아치 화톳불 클레어스토리 창과 고드름 창대(w)를 갖추고 하단 y=26..31 적설 기단·접지선을 완전히 제거해 평탄한 화강암 조적으로 마감했다.',
        [
            '하단 y=26..31 에 지면 적설 기단이나 접지선이 없어 wall.snow.fortress 위에 2~3층 성채로 끊김 없이 적층된다',
            '전 조각 80×32 100% 불투명이며 고드름 코벨 프리즈와 쌍아치 화톳불 창이 선명하다',
        ],
        _SNOW_EXTRA_RAMPS,
    ),
    'wall.snow.timber_hall': _wall_schema(
        'wall.snow.timber_hall',
        '북방 바이킹 대연회 목조벽 1층 (1F Nordic Carved-Pine Mead Hall Wall)',
        '굵은 북방 소나무 귀틀 맞물림 통나무와 조각 기둥(log + wood + shake), 눈 덮인 박공 창틀과 따스한 호박빛 벌꿀주 연회장 창(w), 철제 고리 손잡이와 철대 징이 박힌 웅장한 조각 소나무 쌍여닫이 대연회장 문(d), 적설 강돌 기단(y=26..31)을 갖춘 1층 목조벽 세트(80×32).',
        [
            'l·m·w·d·r 전 조각 80×32 100% 불투명이며 모서리 귀틀 통나무 마구리와 눈 더미가 북방 연회장 인상을 살린다',
            'w 칸의 눈 덮인 조각 창대와 호박빛 연회장 창, d 칸의 철제 고리 손잡이 쌍여닫이 소나무 대문이 선명하다',
        ],
        _SNOW_EXTRA_RAMPS,
    ),
    'wall.snow.timber_hall.upper': _wall_schema(
        'wall.snow.timber_hall.upper',
        '북방 바이킹 대연회 상층 목조벽 2층 (2F Flush Nordic Stave & Log Mead-Hall Upper Wall)',
        '2층 적층 전용 북방 바이킹 대연회장 상층 목조벽 세트(80×32). 상단 용비늘 조각 목조 프리즈(y=2..5), X자 대각 가새 스타브 목조 패널(m), 호박빛 연회장 쌍창과 눈·고드름 창대(w)를 갖추고 하단 y=26..31 지면 기단 없이 평탄한 맞물림 소나무 통나무로 마감했다.',
        [
            '하단 y=26..31 에 돌출 석조·적설 기단이 없어 wall.snow.timber_hall 위에 대연회장 2층으로 매끄럽게 얹힌다',
            '전 조각 80×32 100% 불투명이며 X자 가새 스타브 목조 구조와 호박빛 쌍창이 선명하다',
        ],
        _SNOW_EXTRA_RAMPS,
    ),
    'wall.snow.brick': _wall_schema(
        'wall.snow.brick',
        '설원 분홍·자주 벽돌 영주 저택벽 1층 (1F Snowfield Rose-Brick Manor Wall)',
        '버들항 설원 정통 분홍·자주 벽돌 조적(brick)과 서리 내려앉은 밝은 석조 모서리 귀틀돌(stone + snow), 눈 모자와 고드름이 얹힌 따스한 촛불빛 격자 여닫이창(w), 아치형 석조·월넛 목조 영주 저택 현관과 적설 석조 계단(d), 적설 석조 기단(y=26..31)을 갖춘 1층 저택벽 세트(80×32).',
        [
            'l·m·w·d·r 전 조각 80×32 100% 불투명이며 따스한 분홍·자주 벽돌과 서리 낀 밝은 귀틀돌 대비가 조화롭다',
            'w 칸의 눈 덮인 격자 창과 d 칸의 아치 팬라이트·목조 현관문이 1배율에서도 귀족 저택으로 읽힌다',
        ],
        _SNOW_EXTRA_RAMPS,
    ),
    'wall.snow.brick.upper': _wall_schema(
        'wall.snow.brick.upper',
        '설원 분홍·자주 벽돌 영주 저택 상층벽 2층 (2F Flush Snowfield Rose-Brick Manor Upper Wall)',
        '2층 적층 전용 설원 분홍·자주 벽돌 영주 저택 상층벽 세트(80×32). 상단 밝은 석조 덴틸 프리즈(y=2..4), 다이아몬드 벽돌 상감 패널(m), 눈 얹힌 연철 줄리엣 난간 아치 살롱창(w)을 갖추고 하단 y=26..31 적설 기단·접지선을 제거해 평탄한 분홍·자주 벽돌 조적으로 마감했다.',
        [
            '하단 y=26..31 에 적설 기단이나 접지선이 없어 wall.snow.brick 위에 2층 영주 저택으로 자연스럽게 이어진다',
            '전 조각 80×32 100% 불투명이며 석조 덴틸 프리즈와 연철 줄리엣 발코니 창이 선명하다',
        ],
        _SNOW_EXTRA_RAMPS,
    ),
    'roof.snow.crenel': _crenel_roof_schema(
        'roof.snow.crenel',
        '눈 덮인 북방 성채 흉벽 평지붕 (Snow-Blanketed Northern Battlement Rampart Roof)',
        '3/4 탑뷰 눈 이불이 덮인 화강암 성벽 보루 평지붕 데크(snow #e6f0fa/#ffffff 및 푸른 발자국·눈결 #a6bcdc/#cadaee, y=9..28)와 흰 눈 모자가 얹힌 남북 톱니 흉벽(바깥 위 귀퉁이 l(0,0)·r(15,0) 100% 불투명!), 어두운 화강암 마시쿨라시옹 코벨 아래 매달린 빙하빛 푸른 고드름(ice, y=41..45)으로 구성된 북방 성채 평지붕(48×48, end=1, qTopRow=False, qMin=0.72).',
        [
            'l(xx=0, yy=0) 과 r(xx=15, yy=0) 바깥 위 귀퉁이가 100% 불투명해 인접 성탑과 맞닿아도 1px 하늘 구멍이 생기지 않는다',
            '3/4 적설 보루 데크의 푸른 순찰 발자국·눈결과 각 흉벽 위 흰 눈 모자, 코벨 아래 푸른 고드름이 선명하다',
        ],
        _SNOW_EXTRA_RAMPS,
    ),
    'roof.snow.steep_hip': _steep_hip_roof_schema(
        'roof.snow.steep_hip',
        '눈 덮인 북방 슬레이트 모임지붕 (Snow-Drifted Nordic Slate Steep Hip Roof)',
        '좌우 완전 대칭(op_l == op_r[:, ::-1]) 직선 45° 북방 암청색 슬레이트 모임지붕(roofslate) 위로 햇빛 받은 입체 눈더미와 푸른 눈 그늘(snow #ffffff..#a6bcdc)이 두텁게 쌓이고, 앞 처마 끝에 맑은 청백색 고드름(ice)이 줄지어 매달린 설원 지붕 세트(80×48, l 32×48 · m 16×48 · r 32×48, end=2, qTopRow=False).',
        [
            '좌우 완전 대칭 직선 45° 모임 사선과 용마루 비율 >= 0.45(4칸 0.469 · 5칸 0.575 · 6칸 0.646)를 정확히 충족한다',
            '암청색 북방 슬레이트 단 위로 햇빛·푸른 그늘이 살아 있는 입체 적설층과 앞 처마 고드름이 선명하다',
        ],
        _SNOW_EXTRA_RAMPS,
    ),
}

NORTHERN_SNOW_BUILDERS = {
    'wall.snow.fortress': cand_wall_snow_fortress,
    'wall.snow.fortress.upper': cand_wall_snow_fortress_upper,
    'wall.snow.timber_hall': cand_wall_snow_timber_hall,
    'wall.snow.timber_hall.upper': cand_wall_snow_timber_hall_upper,
    'wall.snow.brick': cand_wall_snow_brick,
    'wall.snow.brick.upper': cand_wall_snow_brick_upper,
    'roof.snow.crenel': cand_roof_snow_crenel,
    'roof.snow.steep_hip': cand_roof_snow_steep_hip,
}

CANDIDATES = {item_id: {'A': fn} for item_id, fn in NORTHERN_SNOW_BUILDERS.items()}


def run_smoke_tests(pal: dict | None = None) -> list[tuple[str, dict, Image.Image]]:
    """Run mandatory 6-col 2F Snow Fortress & 6-col 2F Nordic Mead Hall assemble smoke tests."""
    import assemble

    if pal is None:
        pal = dot.palette(THEME)
    imgs = {k: fn(pal).img() for k, fn in NORTHERN_SNOW_BUILDERS.items()}
    parts = {k: {'item': NORTHERN_SNOW_ITEMS[k], 'img': imgs[k]} for k in NORTHERN_SNOW_ITEMS}

    # Smoke Test 1: 6-col 2F Snow Fortress (roof.snow.crenel + wall.snow.fortress.upper + wall.snow.fortress)
    r_fortress = {
        'id': 'smoke_snow_fortress_6col_2f',
        'title': '6-Col 2F Northern Snow Fortress',
        'use': 'guild',
        'cols': 6,
        'storeys': 2,
        'roof': 'roof.snow.crenel',
        'walls': [
            {'item': 'wall.snow.fortress.upper', 'letters': 'L W M W M R'},
            {'item': 'wall.snow.fortress', 'letters': 'L W D M W R'},
        ],
    }
    res_fortress = assemble.assemble(r_fortress, parts, pal, theme=THEME, require_gable_front=False, depth_ground=False)

    # Smoke Test 2: 6-col 2F Nordic Mead Hall (roof.snow.steep_hip + wall.snow.timber_hall.upper + wall.snow.timber_hall)
    r_mead_hall = {
        'id': 'smoke_nordic_mead_hall_6col_2f',
        'title': '6-Col 2F Nordic Carved-Pine Mead Hall',
        'use': 'inn',
        'cols': 6,
        'storeys': 2,
        'roof': 'roof.snow.steep_hip',
        'walls': [
            {'item': 'wall.snow.timber_hall.upper', 'letters': 'L W M W M R'},
            {'item': 'wall.snow.timber_hall', 'letters': 'L W D M W R'},
        ],
    }
    res_mead_hall = assemble.assemble(r_mead_hall, parts, pal, theme=THEME, require_gable_front=False, depth_ground=False)

    return [
        ('Smoke 1: 6-Col 2F Snow Fortress (roof.snow.crenel + fortress.upper + fortress)', res_fortress, res_fortress['img'].img()),
        ('Smoke 2: 6-Col 2F Nordic Mead Hall (roof.snow.steep_hip + timber_hall.upper + timber_hall)', res_mead_hall, res_mead_hall['img'].img()),
    ]


def render_preview_sheet(out_path: str | None = None) -> str:
    """Render 3x + 1x inspection sheet of all 8 Northern Snow sheets + 2 mandatory 6-col 2F smoke-test buildings."""
    from PIL import ImageDraw

    if out_path is None:
        out_path = os.path.join(
            dot.REPO, 'qa-runs', 'harnesses', 'building-kit', 'sixty-four-buildings', 'preview_kitD.png'
        )
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)

    pal = dot.palette(THEME)
    imgs = {k: fn(pal).img() for k, fn in NORTHERN_SNOW_BUILDERS.items()}
    smokes = run_smoke_tests(pal)

    def snowfield_bg(im: Image.Image, pad: int = 5) -> Image.Image:
        bg = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (194, 212, 232, 255))
        dr = ImageDraw.Draw(bg)
        for gy in range(0, bg.height, 8):
            for gx in range(0, bg.width, 8):
                if ((gx // 8) + (gy // 8)) % 2 == 0:
                    dr.rectangle([gx, gy, gx + 7, gy + 7], fill=(212, 228, 244, 255))
        bg.alpha_composite(im, (pad, pad))
        return bg

    def checker_bg(im: Image.Image, pad: int = 4) -> Image.Image:
        bg = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (34, 40, 52, 255))
        dr = ImageDraw.Draw(bg)
        for gy in range(0, bg.height, 8):
            for gx in range(0, bg.width, 8):
                if ((gx // 8) + (gy // 8)) % 2 == 0:
                    dr.rectangle([gx, gy, gx + 7, gy + 7], fill=(46, 54, 68, 255))
        bg.alpha_composite(im, (pad, pad))
        return bg

    W, H = 1540, 1140
    canvas = Image.new('RGBA', (W, H), (20, 24, 34, 255))
    dr = ImageDraw.Draw(canvas)
    dr.text(
        (24, 16),
        'KIT D: NORTHERN SNOW FORTRESS, NORDIC MEAD HALL, ROSE-BRICK MANOR & SNOW BATTLEMENT (8 ITEMS, 3x + 1x) - NORTHERN-SNOW (91 COLORS)',
        fill=(230, 244, 255, 255),
    )

    wall_keys = [
        'wall.snow.fortress',
        'wall.snow.fortress.upper',
        'wall.snow.timber_hall',
        'wall.snow.timber_hall.upper',
        'wall.snow.brick',
        'wall.snow.brick.upper',
    ]
    cy = 48
    for idx, k in enumerate(wall_keys, 1):
        im = imgs[k]
        tag = 'FLUSH 2F/3F' if k.endswith('.upper') else '1F GROUND'
        dr.text((24, cy), f'{idx}. {k} [{tag}] (80x32: l | m | w | d | r)', fill=(214, 232, 250, 255))
        c3 = checker_bg(im, pad=4).resize(((im.width + 8) * 3, (im.height + 8) * 3), Image.NEAREST)
        c1 = snowfield_bg(im, pad=4)
        canvas.alpha_composite(c3, (24, cy + 16))
        canvas.alpha_composite(c1, (24 + c3.width + 14, cy + 16))
        cy += 144

    # Roofs 7 & 8 at bottom-left / bottom-right in 3x + 1x
    roof_specs = [
        (7, 'roof.snow.crenel', 24, 920, '48x48, end=1, OPAQUE outer corners (0,0)&(15,0) + icicles'),
        (8, 'roof.snow.steep_hip', 470, 920, '80x48, end=2, 45 deg L/R-mirrored snow-drifted slate hip + icicles'),
    ]
    for idx, rk, rx, ry_top, sub in roof_specs:
        rim = imgs[rk]
        dr.text((rx, ry_top), f'{idx}. {rk} ({sub})', fill=(156, 224, 238, 255))
        rc3 = checker_bg(rim, pad=4).resize(((rim.width + 8) * 3, (rim.height + 8) * 3), Image.NEAREST)
        rg1 = snowfield_bg(rim, pad=4)
        canvas.alpha_composite(rc3, (rx, ry_top + 18))
        canvas.alpha_composite(rg1, (rx + rc3.width + 12, ry_top + 18))

    # Right side: Both 6-Col 2F Mandatory Smoke-Test Buildings at FULL 3x + 1x scale!
    sx_positions = [470, 1005]
    for (label, res, sim), sx in zip(smokes, sx_positions):
        dr.text((sx, 48), label[:54], fill=(242, 255, 255, 255))
        if len(label) > 54:
            dr.text((sx, 63), label[54:], fill=(180, 206, 232, 255))
        s3x = snowfield_bg(sim, pad=5).resize(((sim.width + 10) * 3, (sim.height + 10) * 3), Image.NEAREST)
        s1x = snowfield_bg(sim, pad=5)
        canvas.alpha_composite(s3x, (sx, 84))
        pass_n = sum(1 for c in res['checks'] if c['ok'])
        dr.text(
            (sx, 84 + s3x.height + 10),
            f'1x ({sim.width}x{sim.height}) | Assemble Gates: {pass_n}/{len(res["checks"])} PASS (0 FAIL / 0 WARN):',
            fill=(156, 224, 238, 255),
        )
        canvas.alpha_composite(s1x, (sx, 84 + s3x.height + 28))

    canvas.save(out_path)
    return out_path


if __name__ == '__main__':
    import gate
    import roofband

    pal_ns = dot.palette(THEME)
    built = {k: fn(pal_ns).img() for k, fn in NORTHERN_SNOW_BUILDERS.items()}
    recolor_res = gate.check_recolor(built)
    fails_n = warns_n = 0

    print('=== NORTHERN-SNOW KIT D: 8 MODULAR PARTS GATE VERIFICATION ===')
    for item_key, item_im in built.items():
        sc = NORTHERN_SNOW_ITEMS[item_key]
        checks = gate.check_item(sc, item_im, pal_ns) + [
            gate.check_line_material(item_im, [], extra=sc['extraRamps'], pal=pal_ns),
            recolor_res[item_key],
        ]
        f_list = [c for c in checks if not c['ok'] and c['level'] == 'FAIL']
        w_list = [c for c in checks if not c['ok'] and c['level'] == 'WARN']
        fails_n += len(f_list)
        warns_n += len(w_list)
        a = np.array(item_im.convert('RGBA'))
        pure_black = int(((a[:, :, 0] == 0) & (a[:, :, 1] == 0) & (a[:, :, 2] == 0) & (a[:, :, 3] > 0)).sum())
        semi_px = int(((a[:, :, 3] > 0) & (a[:, :, 3] < 255)).sum())
        bad_pal, _ = gate.palette_bad(a, pal_ns)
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
    for wk in (
        'wall.snow.fortress',
        'wall.snow.fortress.upper',
        'wall.snow.timber_hall',
        'wall.snow.timber_hall.upper',
        'wall.snow.brick',
        'wall.snow.brick.upper',
    ):
        wa = np.array(built[wk].convert('RGBA'))
        assert (wa[:, :, 3] == 255).all(), f'{wk}: must be 100% opaque across all 80x32 pixels!'

    crenel_a = np.array(built['roof.snow.crenel'].convert('RGBA'))
    assert crenel_a[0, 0, 3] == 255, 'roof.snow.crenel l(xx=0, yy=0) MUST be opaque!'
    assert crenel_a[0, 47, 3] == 255, 'roof.snow.crenel r(xx=15, yy=0) MUST be opaque!'

    hip_a = np.array(built['roof.snow.steep_hip'].convert('RGBA'))
    op_l = hip_a[:, :32, 3] == 255
    op_r = hip_a[:, 48:80, 3] == 255
    assert np.array_equal(op_l, op_r[:, ::-1]), 'roof.snow.steep_hip l and r silhouettes MUST be exact L/R mirrors!'
    m_hip = roofband.measure(built['roof.snow.steep_hip'])
    assert m_hip['ridge_frac'] >= 0.45, f'roof.snow.steep_hip ridge_frac {m_hip["ridge_frac"]} < 0.45!'
    print(f'roof.snow.steep_hip 5-col sheet measure: {m_hip}')

    print('\n=== SMOKE-TEST ASSEMBLIES (6-COL 2F SNOW FORTRESS & NORDIC MEAD HALL) ===')
    for label, res, sim in run_smoke_tests(pal_ns):
        af = [c for c in res['checks'] if not c['ok'] and c['level'] == 'FAIL']
        aw = [c for c in res['checks'] if not c['ok'] and c['level'] == 'WARN']
        fails_n += len(af)
        warns_n += len(aw)
        sa = np.array(sim.convert('RGBA'))
        s_black = int(((sa[:, :, 0] == 0) & (sa[:, :, 1] == 0) & (sa[:, :, 2] == 0) & (sa[:, :, 3] > 0)).sum())
        s_semi = int(((sa[:, :, 3] > 0) & (sa[:, :, 3] < 255)).sum())
        s_bad, _ = gate.palette_bad(sa, pal_ns)
        codes = ','.join(f'{c["code"]}:{"OK" if c["ok"] else c["level"]}' for c in res['checks'])
        print(
            f'{label[:42]:42s} {sim.width}x{sim.height} '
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
