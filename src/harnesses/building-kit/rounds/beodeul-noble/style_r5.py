"""building-kit beodeul-noble style-r5 후보 — 그리기 에이전트가 쓴다(행 문자열 손 도트, 팔레트 램프 글자만).

버들항 귀족 구역 · 화풍 판(줄 글자 A·B·C 가 곧 줄).
한 후보 키의 항목 전부를 같은 에이전트가 그린다. 함수는 (dot.Cv, meta) 를 돌려준다. meta 는 비어 있어도 된다. hex 색 금지.
"""
import dot

ROUND = 'style-r5'
WAVE = 'style'
NOTES = {}

# >>> cand_roof_mansard_A
def cand_roof_mansard_A():
    leg = dot.legend(
        'beodeul-noble',
        z=('roof', 0), a=('roof', 1), b=('roof', 2), c=('roof', 3), d=('roof', 4), e=('roof', 5),
        v=('shutter', 1),
    )
    # 5x3 (80x48): Outer 16px cols (l x=0..15, r x=16..31) are 100% transparent for y=0..15 (min opaque y=16 -> A8 pass at ay=0!),
    # rising smoothly from (x=0, y=31) through (x=15, y=16) up to (x=31, y=0) on l and symmetric on r, with continuous hip arrises!
    l = (
        '...............................b',  # 00 (x=31 opaque; outer x=0..15 transparent for y=0..15!)
        '..............................ee',  # 01 ridge crest gold-cream
        '.............................bdd',  # 02 ridge crest terracotta
        '............................azbz',  # 03 ridge collar shadow
        '...........................adcbb',  # 04 upper mansard slope c1
        '..........................adcbba',  # 05
        '.........................abaazaz',  # 06 course shadow
        '........................addccbbc',  # 07 c2
        '.......................addccbbaa',  # 08
        '......................accbaabbaa',  # 09
        '.....................abbaazazbbz',  # 10 course shadow
        '....................addccbbccbbc',  # 11 c3
        '...................addccbbaabbcc',  # 12
        '..................accbbaaabbaabb',  # 13
        '.................abbaazaazbbazaz',  # 14 course shadow
        '................addccbbccbbccbbc',  # 15 c4 (x=16..31 opaque; x=0..15 still 100% transparent!)
        '...............addccbbaabbccbbaa',  # 16 (x=15..31 opaque -> min opaque y = 16 in outer col!)
        '..............accbbaaabbaabbaabb',  # 17
        '............addcbaazaazabbazazbb',  # 18 curved mansard hip shoulder (hip arris flows to x=9 at y=30)
        '...........addccbbdzcbbccbbccbbc',  # 19 c5
        '.........addccbbaadzbccbbaabbccb',  # 20
        '........accbbaaabdzbbaabbaabbaab',  # 21
        '.......acbaazaazazzzbbazazbbazaz',  # 22 course shadow
        '......addccbbccbdzcbbccbbccbbccb',  # 23 c6
        '.....addccbbaabdzbbccbbaabbccbba',  # 24
        '....acbbaaabbadzbbbaabbaabbaabba',  # 25
        '...abaazaazaazzzazbbazazbbazazbb',  # 26 course shadow
        '..addccbbccbdzccbbccbbccbbccbbcb',  # 27 c7
        '.addccbbaabdzbbccbbaabbccbbaabbc',  # 28
        '.abbaaabbadzbbbaabbaabbaabbaabba',  # 29
        'addccddccdzddccddccddccddccddccd',  # 30 mansard curb highlight (hip arris at x=9..10!)
        'aazzzazzzzzaazzzazzzazzzazzzazzz',  # 31 mansard break deep shadow (x=0, y=31 opaque; F gate)
        'zzaazzaazzbbaazzaazzaazzaazzaazz',  # 32 steep lower hip arris continues from x=9 -> x=0 at eave!
        'accbbccbzbbaccbbaccbbaccbbaccbbc',  # 33 steep lower mansard skirt s1 (z at x=8)
        'acbbabbzbbabbaaabbaaabbaaabbaabb',  # 34
        'abaazazzzzaazbzaazbzaazbzaazbzaa',  # 35 steep course shadow (z at x=7)
        'accbbczbbaccbbaccbbaccbbaccbbacc',  # 36 s2 (z at x=6)
        'acbbabzbbabbaaabbaaabbaaabbaaabb',  # 37 (z at x=6)
        'abaazzzzzaazbzaazbzaazbzaazbzaaz',  # 38 steep course shadow (z at x=5)
        'accbzbbabbabbabbabbabbabbabbabba',  # 39 s3 (z at x=4)
        'acbbzbbabbaaabbaaabbaaabbaaabbaa',  # 40 (z at x=4)
        'aazzzzzaazazaazazaazazaazazaazaz',  # 41 steep course shadow (z at x=3)
        'abzbbabbaaabbaaabbaaabbaaabbaabb',  # 42 s4 (z at x=2)
        'aazaaabaaaabaaaabaaaabaaaabaaaab',  # 43 (z at x=2)
        'zzazzzzaazzzaazzzaazzzaazzzaazzz',  # 44 eave drip (z at x=1)
        'zbbbbaabbabbabbabbabbabbabbabbaa',  # 45 eave fascia molding (z at x=0)
        'azzaazzaazzaazzaazzaazzaazzaazza',  # 46 eave fascia shadow
        'vzzvvzzvvzzvvzzvvzzvvzzvvzzvvzzv',  # 47 eave soffit
    )
    m = (
        'baabbaabbaabbaab',  # 00 col 0 == col 15!
        'beecbeecbeecbeeb',  # 01
        'bddbbddbbddbbddb',  # 02
        'zbzazbzazbzazbzz',  # 03
        'cbbccbbccbbccbbc',  # 04
        'bccbbaabbccbbaab',  # 05
        'zazbbazazbbazazz',  # 06
        'bccbbccbbccbbccb',  # 07
        'cbbaabbccbbaabbc',  # 08
        'baabbaabbaabbaab',  # 09
        'zazbbazazbbazazz',  # 10
        'bccbbccbbccbbccb',  # 11
        'cbbaabbccbbaabbc',  # 12
        'baabbaabbaabbaab',  # 13
        'zbbazazbbazazbbz',  # 14
        'cbbccbbccbbccbbc',  # 15
        'cbbaabbccbbaabbc',  # 16
        'baabbaabbaabbaab',  # 17
        'zazbbazazbbazazz',  # 18
        'bccbbccbbccbbccb',  # 19
        'cbbaabbccbbaabbc',  # 20
        'baabbaabbaabbaab',  # 21
        'zbbazazbbazazbbz',  # 22
        'cbbccbbccbbccbbc',  # 23
        'cbbaabbccbbaabbc',  # 24
        'baabbaabbaabbaab',  # 25
        'zazbbazazbbazazz',  # 26
        'bccbbccbbccbbccb',  # 27
        'cbbaabbccbbaabbc',  # 28
        'baabbaabbaabbaab',  # 29
        'dccddccddccddccd',  # 30
        'zzzazzzazzzazzzz',  # 31
        'baazzaazzaazzaab',  # 32
        'cbbaccbbaccbbacc',  # 33
        'baaabbaaabbaaabb',  # 34
        'azbzaazbzaazbzaa',  # 35
        'baccbbaccbbaccbb',  # 36
        'aabbaaabbaaabbaa',  # 37
        'zbzaazbzaazbzaaz',  # 38
        'babbabbabbabbabb',  # 39
        'aaabbaaabbaaabba',  # 40
        'zazaazazaazazaaz',  # 41
        'baaabbaaabbaaabb',  # 42
        'aaaabaaaabaaaaba',  # 43
        'azzzaazzzaazzzaa',  # 44
        'bbabbabbabbabbab',  # 45
        'azzaazzaazzaazza',  # 46
        'vzzvvzzvvzzvvzzv',  # 47
    )
    r = (
        'b...............................',  # 00 (x=0 opaque; outer x=16..31 transparent for y=0..15!)
        'bz..............................',  # 01
        'bdz.............................',  # 02
        'zbzz............................',  # 03
        'cbbaz...........................',  # 04
        'bccbaz..........................',  # 05
        'zazbazz.........................',  # 06
        'bccbbcbz........................',  # 07
        'cbbaabbaz.......................',  # 08
        'baabbaabbz......................',  # 09
        'zazbbazazzz.....................',  # 10
        'bccbbccbbcbz....................',  # 11
        'cbbaabbccbbaz...................',  # 12
        'baabbaabbaabbz..................',  # 13
        'zbbazazbbazazzz.................',  # 14
        'cbbccbbccbbccbbz................',  # 15
        'cbbaabbccbbaabbbz...............',  # 16
        'baabbaabbaabbaabbz..............',  # 17
        'zazbbazazbbazzbbaazz............',  # 18 hip arris flows diagonally x=13 -> x=22 at y=30!
        'bccbbccbbccbczbbaabzz...........',  # 19
        'cbbaabbccbbaabzbbbaabzz.........',  # 20
        'baabbaabbaabbazzaazzaazz........',  # 21
        'zbbazazbbazazbzzzzzzaazzz.......',  # 22
        'cbbccbbccbbccbbczbbaabbaaz......',  # 23
        'cbbaabbccbbaabbczbbaabbaabz.....',  # 24
        'baabbaabbaabbaabbzzaazzaaazz....',  # 25
        'zazbbazazbbazazbbzzzzzaazaazz...',  # 26
        'bccbbccbbccbbccbbcczbbaabbaabz..',  # 27
        'cbbaabbccbbaabbccbczbbaabbaabbz.',  # 28
        'baabbaabbaabbaabbaabzzaazzaaaaz.',  # 29
        'dccddccddccddccddccddbzbbaabbaaz',  # 30 mansard curb extends cleanly to hip arris at x=22!
        'zzzazzzazzzazzzazzzazzzzzazzzazz',  # 31 mansard break (x=31, y=31 opaque; F gate)
        'baazzaazzaazzaazzaazzaazzzzzazzz',  # 32 steep lower hip arris continues x=23 -> x=31 at eave!
        'cbbaccbbaccbbaccbbaccbbzbaabbazz',  # 33 (z at x=23)
        'baaabbaaabbaaabbaaabbaazbaaaazzz',  # 34
        'azbzaazbzaazbzaazbzaazbzzzzaazzz',  # 35 (z at x=24)
        'baccbbaccbbaccbbaccbbcczbbabbazz',  # 36 (z at x=25)
        'aabbaaabbaaabbaaabbaabbzbaaaazzz',  # 37
        'zbzaazbzaazbzaazbzaazaabzzzzazzz',  # 38 (z at x=26)
        'babbabbabbabbabbabbabbbbabzbaazz',  # 39 (z at x=26..27)
        'aaabbaaabbaaabbaaabbaabaabzaaazz',  # 40
        'zazaazazaazazaazazaazaazazzzzzzz',  # 41 (z at x=28)
        'baaabbaaabbaaabbaaabbaabbabzbazz',  # 42 (z at x=29)
        'aaaabaaaabaaaabaaaabaaaabaaazazz',  # 43
        'azzzaazzzaazzzaazzzaazzzaazzzzzz',  # 44 (z at x=30)
        'bbabbabbabbabbabbabbabbbbaabbabz',  # 45 (z at x=31)
        'azzaazzaazzaazzaazzaazzaazzaazzz',  # 46
        'vzzvvzzvvzzvvzzvvzzvvzzvvzzvvzzv',  # 47
    )
    rows = [la + ma + ra for la, ma, ra in zip(l, m, r)]
    return dot.grid(rows, leg), {}
# <<< cand_roof_mansard_A

# >>> cand_roof_mansard_B
def cand_roof_mansard_B():
    raise NotImplementedError('cand_roof_mansard_B' + " — 그리기 에이전트가 채운다")
# <<< cand_roof_mansard_B

# >>> cand_roof_mansard_C
def cand_roof_mansard_C():
    raise NotImplementedError('cand_roof_mansard_C' + " — 그리기 에이전트가 채운다")
# <<< cand_roof_mansard_C

# >>> cand_wall_storey_A
def cand_wall_storey_A():
    leg = dot.legend(
        'beodeul-noble',
        a=('stucco', 0), b=('stucco', 1), c=('stucco', 2), d=('stucco', 3), e=('stucco', 4),
        u=('shutter', 0), v=('shutter', 1), w=('shutter', 2), r=('shutter', 3), R=('shutter', 4),
        o=('shutter', 5), g=('shutter', 6),
        k=('stone', 1), n=('stone', 2), p=('stone', 3), q=('stone', 4), W=('stone', 5),
        G=('iron', 4), H=('iron', 5), K=('wood', 6),
    )
    # l: 16x32 — 100% opaque! x=0 dark outer edge, x=1..3 cream pilaster shaft, x=4 inner pilaster groove, y=0..1 dark roof-eave shadow
    l = (
        'vggvagggggagggga',  # 00 dark roof-eave soffit shadow
        'gbaagaaabaaaabaa',  # 01 dark roof-eave cast shadow + subtle pilaster head
        'geedgbbbcbbbbcbb',  # 02 pilaster upper capital transition
        'geedaddddddddddd',  # 03 sunlit cream pilaster shaft + stucco field
        'geedaddccddddddd',  # 04
        'gccdgddddddddddd',  # 05 pilaster capital necking groove
        'geeeaddddddddccd',  # 06 pilaster astragal highlight ring
        'geedaddddddddddd',  # 07
        'geedaddbbddddddd',  # 08
        'geedaddddddddddd',  # 09
        'geedaddddddddddd',  # 10
        'geedaddddddddccd',  # 11
        'geedaddddddddddd',  # 12
        'geedaddccddddddd',  # 13
        'geedaddddddddddd',  # 14
        'geedaddddddddddd',  # 15
        'geedaddddddddbbd',  # 16
        'geedaddddddddddd',  # 17
        'geedaddccddddddd',  # 18
        'geedaddddddddddd',  # 19
        'geedaddddddddddd',  # 20
        'gccdgccccccccccc',  # 21 dado rail upper shadow
        'geeeeeeeeeeeeeee',  # 22 dado rail highlight
        'gccdgbbbbbbbbbbb',  # 23 dado rail underside shadow
        'geedaddddddddddd',  # 24 lower wainscot stucco
        'geedaddccddddddd',  # 25
        'geedaddddddddccd',  # 26
        'geedgccccccccccc',  # 27 plinth collar
        'nWWqpqqqqqqqqqqq',  # 28 projecting pilaster plinth cap + stone base
        'nqqppnpppppppppp',  # 29 ashlar foundation top
        'nqqppnpnppppnppp',  # 30 ashlar foundation mid
        'kppnnknknnnnknnn',  # 31 ground contact dark stone
    )
    # m: 16x32 — 100% opaque, tileable='x' (col 0 == col 15 -> S seam = 0.0)
    m = (
        'ggggaggggaggggag',  # 00
        'aaabaaaabaaaabaa',  # 01
        'bbbcbbbbcbbbbcbb',  # 02
        'dddddddddddddddd',  # 03
        'dddccddddddddddd',  # 04
        'dddddddddddccddd',  # 05
        'dddddddddddddddd',  # 06
        'dddddbbddddddddd',  # 07
        'dddddddddddddddd',  # 08
        'ddddddddddccdddd',  # 09
        'dddddddddddddddd',  # 10
        'ddccdddddddddddd',  # 11
        'dddddddddddddddd',  # 12
        'dddddddddbbddddd',  # 13
        'dddddddddddddddd',  # 14
        'ddddccdddddddddd',  # 15
        'dddddddddddddddd',  # 16
        'dddddddddddccddd',  # 17
        'dddddddddddddddd',  # 18
        'dddbbddddddddddd',  # 19
        'dddddddddddddddd',  # 20
        'cccccccccccccccc',  # 21 dado rail upper
        'eeeeeeeeeeeeeeee',  # 22 dado rail highlight
        'bbbbbbbbbbbbbbbb',  # 23 dado rail shadow
        'dddddddddddddddd',  # 24
        'ddddccdddddddddd',  # 25
        'ddddddddddccdddd',  # 26
        'cccccccccccccccc',  # 27
        'qqqqqqqqqqqqqqqq',  # 28
        'pppppppppppppppp',  # 29
        'ppnppppnppppnppp',  # 30
        'nnknnnnknnnnknnn',  # 31
    )
    # w: 16x32 — 100% opaque, noble casement window with symmetric 3px burgundy shutters + stone hood & sill
    w_pc = (
        'ggggaggggaggggag',  # 00
        'aaabaaaabaaaabaa',  # 01
        'bbbcbbbbcbbbbcbb',  # 02
        'dddddddddddddddd',  # 03
        'dddWWqqqqqqqqddd',  # 04 window cornice hood top
        'ddqeeeeeeeeeeqad',  # 05 hood fascia
        'ddcaaaaaaaaaagbd',  # 06 hood shadow
        'ddwRRvHHvGuvrrvd',  # 07 symmetric 3px left & right burgundy shutters
        'ddwrrvGHvuuvrwva',  # 08
        'ddwRRvuuvuuvrrva',  # 09
        'ddwrrvuuvuuvrwva',  # 10
        'ddwRRvvvvvvvrrva',  # 11 horizontal transom bar
        'ddwrrvGuvuuvrwva',  # 12 lower panes
        'ddwRRvuuvuuvrrva',  # 13
        'ddwrrvuuvGHvrwva',  # 14
        'ddwRRvuuvGuvrrva',  # 15
        'ddwrrvuuvuuvrwva',  # 16
        'ddwwwvvvvvvvwwva',  # 17 window bottom frame
        'ddWeeeeeeeeeeqqd',  # 18 projecting stone sill top
        'ddqqqqqqqqqqppad',  # 19 sill front
        'ddaggggggggggaad',  # 20 sill cast shadow
        'cccccccccccccccc',  # 21 dado rail upper
        'eeeeeeeeeeeeeeee',  # 22 dado rail highlight
        'bbbbbbbbbbbbbbbb',  # 23 dado rail shadow
        'dddddddddddddddd',  # 24
        'dddccddddddccddd',  # 25
        'dddddddddddddddd',  # 26
        'cccccccccccccccc',  # 27
        'qqqqqqqqqqqqqqqq',  # 28
        'pppppppppppppppp',  # 29
        'ppnppppnppppnppp',  # 30
        'nnknnnnknnnnknnn',  # 31
    )
    # d: 16x32 — 100% opaque, tall noble manor entrance door w/ transom fanlight, paneled leaves, stone threshold
    d_pc = (
        'ggggaggggaggggag',  # 00
        'aaabaaaabaaaabaa',  # 01
        'bbbcbbbbcbbbbcbb',  # 02
        'ddWWqqqqqqqqqqdd',  # 03 door pediment top
        'dqeeeeeeeeeeeeqd',  # 04 pediment cornice
        'dpaaaaaaaaaaaagd',  # 05 cornice shadow
        'dqevvvvvvvvvvqad',  # 06 outer door head
        'dqevHHuvvvGuvepd',  # 07 glass transom fanlight
        'dqevGHuvvvuuvepd',  # 08
        'dqevvvvvvvvvvepd',  # 09 transom bar
        'dqevwwwwvwwwwepd',  # 10 upper door rail
        'dqevwooovwooovpd',  # 11 upper panels
        'dqevwooovwooovpd',  # 12
        'dqevwooovwooovpd',  # 13
        'dqevwwwwvwwwwvpd',  # 14 upper panel bottom
        'dqevvvvvvvvvvvpd',  # 15 lock rail
        'dqevwwwwvwwwwvpd',  # 16
        'dqevwooovwoKKvpd',  # 17 brass handle K
        'dqevwooovwoKKvpd',  # 18
        'dqevwooovwooovpd',  # 19
        'dqevwwwwvwwwwvpd',  # 20 mid rail
        'ccevvvvvvvvvvpcc',  # 21 dado rail meets jambs
        'eeevwwwwvwwwwpee',  # 22 lower panels
        'bbevwooovwooovpb',  # 23
        'dqevwooovwooovpd',  # 24
        'dqevwooovwooovpd',  # 25
        'dqevwwwwvwwwwvpd',  # 26 bottom kick rail
        'cqevvvvvvvvvvpqc',  # 27
        'qqWeeeeeeeeeeqqq',  # 28 upper stone step
        'ppWWWWWWWWWWWqqp',  # 29 bright threshold step
        'ppqqqqqqqqqqqppp',  # 30 threshold riser
        'nnpppppppppppnnn',  # 31 threshold ground contact
    )
    # r: 16x32 — 100% opaque! x=11..14 classical cream pilaster + x=15 1px dark outer edge, y=0..1 dark roof-eave shadow
    r = (
        'ggggaggggagggvgv',  # 00 dark roof-eave soffit shadow
        'aaabaaaabaaagbag',  # 01 dark roof-eave cast shadow + pilaster head
        'bbbcbbbbcbbgedcg',  # 02 pilaster upper capital transition
        'ddddddddddceedcg',  # 03 cream pilaster shaft (top-left lit e->d->c) + x=15 dark edge g
        'ddddccddddceedcg',  # 04
        'ddddddddddgcbccg',  # 05 pilaster capital necking groove
        'ddccddddddceedcg',  # 06 pilaster astragal highlight ring
        'ddddddddddceedcg',  # 07
        'dddddbbdddceedcg',  # 08
        'ddddddddddceedcg',  # 09
        'ddddddddddceedcg',  # 10
        'ddccddddddceedcg',  # 11
        'ddddddddddceedcg',  # 12
        'ddddddccddceedcg',  # 13
        'ddddddddddceedcg',  # 14
        'ddddddddddceedcg',  # 15
        'ddbbddddddceedcg',  # 16
        'ddddddddddceedcg',  # 17
        'ddddddccddceedcg',  # 18
        'ddddddddddceedcg',  # 19
        'ddddddddddceedcg',  # 20
        'ccccccccccgcbccg',  # 21 dado rail upper shadow
        'eeeeeeeeeeeeedcg',  # 22 dado rail highlight
        'bbbbbbbbbbgcbccg',  # 23 dado rail underside shadow
        'ddddddddddceedcg',  # 24
        'ddddccddddceedcg',  # 25
        'ddccddddddceedcg',  # 26
        'ccccccccccgcbccg',  # 27 plinth collar
        'qqqqqqqqqqpWWqpn',  # 28 projecting pilaster plinth cap + dark stone edge
        'ppppppppppnpqqpn',  # 29
        'ppnppppnppnpqqpn',  # 30
        'nnknnnnknnnppnnk',  # 31
    )
    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l, m, w_pc, d_pc, r)]
    return dot.grid(rows, leg), {}
# <<< cand_wall_storey_A

# >>> cand_wall_storey_B
def cand_wall_storey_B():
    raise NotImplementedError('cand_wall_storey_B' + " — 그리기 에이전트가 채운다")
# <<< cand_wall_storey_B

# >>> cand_wall_storey_C
def cand_wall_storey_C():
    raise NotImplementedError('cand_wall_storey_C' + " — 그리기 에이전트가 채운다")
# <<< cand_wall_storey_C

# >>> cand_wall_ivy_A
def cand_wall_ivy_A():
    leg = dot.legend(
        'beodeul-noble',
        a=('stucco', 0), b=('stucco', 1), c=('stucco', 2), d=('stucco', 3), e=('stucco', 4),
        u=('shutter', 0), v=('shutter', 1), w=('shutter', 2), r=('shutter', 3), R=('shutter', 4),
        o=('shutter', 5), g=('shutter', 6),
        k=('stone', 1), n=('stone', 2), p=('stone', 3), q=('stone', 4), W=('stone', 5),
        i=('ivy', 0), j=('ivy', 1), y=('ivy', 2), Y=('ivy', 3), L=('ivy', 4),
        G=('iron', 4), H=('iron', 5), K=('wood', 6),
    )
    # 5x2 (80x32): 100% opaque across all 5 pieces; 5 DISTINCT asymmetric organic climbing ivy silhouettes rooted in stone plinth!
    # l: Tall pyramidal corner garden creeper (y=5..30) tapering naturally upward along inner pilaster seam
    l = (
        'vggvagggggagggga',  # 00 soffit shadow
        'gbaagaaabaaaabaa',  # 01 eave shadow
        'geedgbbbcbbbbcbb',  # 02 pilaster capital clean
        'geedaddddddddddd',  # 03
        'geedaddccddddddd',  # 04
        'gccdLYdddddddddd',  # 05 delicate top corner shoot tip
        'geeeYYyddddddccd',  # 06
        'geedyyjidddddddd',  # 07
        'geedLYYyyddddddd',  # 08 upper leaf cluster
        'geedyyjjyddddddd',  # 09
        'geedaijYYydddddd',  # 10 soft natural leaf lobe
        'geedLYYyyjdddcdd',  # 11
        'geedyyjjiadddddd',  # 12
        'geedijYYyddddddd',  # 13
        'geedLYYyyjdddddd',  # 14 widens gradually toward dado
        'geedyyjjyyaddddd',  # 15
        'geedaijYYydddbbd',  # 16
        'geedLYYyyjdddddd',  # 17
        'geedyyjjyyccdddd',  # 18
        'geedijYYyyjddddd',  # 19
        'geedLYYyyLYydddd',  # 20 lush corner base bush
        'gccdyyjjyyjicccc',  # 21 climbs across dado rail
        'geeeLYYyyYYyeeee',  # 22
        'gccdyyjjyyjjbbbb',  # 23
        'geedLYYyyLYyyddd',  # 24 broad corner garden foliage
        'geedyyjjyyjjyjad',  # 25
        'geedijjYYyyjjiad',  # 26
        'geedyyjjiijjiicc',  # 27 rooted along plinth crown
        'nWWqjjiiqqjjiiqq',  # 28 anchored in stone plinth (outer pilaster x=0..2 intact!)
        'nqqpiiiipppiiipp',  # 29
        'nqqppnpnppppnppp',  # 30
        'kppnnknknnnnknnn',  # 31
    )
    # m: Wide S-curved forked garden bush (y=9..30), open airy cream stucco above (y=2..8)
    m = (
        'ggggaggggaggggag',  # 00 col 0 & col 15 match wall.storey (S=0.0, zero cut leaves!)
        'aaabaaaabaaaabaa',  # 01
        'bbbcbbbbcbbbbcbb',  # 02
        'dddddddddddddddd',  # 03
        'dddccddddddddddd',  # 04
        'dddddddddddccddd',  # 05
        'dddddddddddddddd',  # 06
        'dddddbbddddddddd',  # 07
        'dddddddddddddddd',  # 08
        'ddddddddddLLYddd',  # 09 upper-right botanical shoot
        'dddddddddyLYyjdd',  # 10
        'ddccdddddyyjjyad',  # 11
        'ddddddddddijYYdd',  # 12
        'dddddddddddYYydd',  # 13 curves left toward center
        'dddLLYddddyyjadd',  # 14 counter-balancing mid-left cluster
        'ddyLYyjddLYyaddd',  # 15
        'ddyyjjyadyyjiddd',  # 16
        'dddijYYyijaaaddd',  # 17 two branches join in an S-fork
        'dddddyyjjddddddd',  # 18
        'ddddLYYyyjdddddd',  # 19
        'dddyyjjyyjaddddd',  # 20
        'cccijaiyyjjccccc',  # 21 crosses dado rail centrally
        'eeeeLLYyyjieeeee',  # 22
        'bbbbyyjjYYyybbbb',  # 23
        'ddLYYyyLYyyjjydd',  # 24 lush grounded shrub base
        'ddyyjjyyjjyyjiad',  # 25
        'ddijjiiyyjjiiadd',  # 26
        'cccjjiiccjjiiccc',  # 27
        'qqqjjiiqqjjiiqqq',  # 28 rooted in stone plinth
        'ppppiiipppiiippp',  # 29
        'ppnppppnppppnppp',  # 30
        'nnknnnnknnnnknnn',  # 31
    )
    # w: Low-to-mid right-cheek & window-sill creeper (y=12..30) — upper window hood & left shutter 100% sunny & clear, zero left vertical post!
    w_pc = (
        'ggggaggggaggggag',  # 00
        'aaabaaaabaaaabaa',  # 01
        'bbbcbbbbcbbbbcbb',  # 02
        'dddddddddddddddd',  # 03 sunny open stucco above window
        'dddWWqqqqqqqqddd',  # 04 window cornice hood completely clear
        'ddqeeeeeeeeeeqad',  # 05
        'ddcaaaaaaaaaagbd',  # 06
        'ddwRRvHHvGuvrrvd',  # 07 upper shutters & glass 100% clear
        'ddwrrvGHvuuvrwva',  # 08
        'ddwRRvuuvuuvrrva',  # 09
        'ddwrrvuuvuuvrwva',  # 10
        'ddwRRvvvvvvvrrva',  # 11
        'ddwrrvGuvuuvrLYd',  # 12 delicate right tendril curls onto lower-right shutter
        'ddwRRvuuvuuvrYYd',  # 13
        'ddwrrvuuvGHvryjd',  # 14
        'ddwRRvuuvGuvYYyd',  # 15
        'ddwrrvuuvuuvyyjd',  # 16
        'ddwwwvvvvvvLYyjd',  # 17 drapes over right corner of stone sill
        'ddWeeeeeeeeyyjid',  # 18
        'ddqqqqqqqqLYYjid',  # 19
        'ddaggggggyyjjijd',  # 20 tucks into sill shadow
        'ccccccccLYYyyjcc',  # 21 climbs across right dado rail
        'eeeeeeeeyyjjyiee',  # 22
        'bbbbbbbLYYyyjibb',  # 23 widens organically toward plinth base
        'ddddddLYYyyYYydd',  # 24
        'dddddyyjjyyjjyad',  # 25
        'dddLYyjjiiyyjiad',  # 26 low creeping base runner along plinth
        'cccyyjjiiccjjiic',  # 27
        'qqqjjiiqqqqjjiqq',  # 28 rooted in stone plinth
        'ppppiiipppppiiip',  # 29
        'ppnppppnppppnppp',  # 30
        'nnknnnnknnnnknnn',  # 31
    )
    # d: Romantic doorway arch vine climbing left jamb continuously & draping onto door pediment crown (fanlight, leaves & handle 100% clear!)
    d_pc = (
        'ggggaggggaggggag',  # 00
        'aaabaaaabaaaabaa',  # 01
        'bbLLYbbbcbbbbcbb',  # 02 drapes onto left-center door pediment!
        'dLYYyyLLYqqqqqdd',  # 03 crowns pediment top asymmetrically
        'dyyjjyyjeeeeeeqd',  # 04
        'dijaijjaaaaaaagd',  # 05
        'dYYvvvvvvvvvvqad',  # 06 continuous climbing stem along left door architrave
        'dyjvHHuvvvGuvepd',  # 07 transom glass clear
        'dijvGHuvvvuuvepd',  # 08
        'dYevvvvvvvvvvepd',  # 09
        'dyevwwwwvwwwwepd',  # 10
        'djevwooovwooovpd',  # 11
        'dievwooovwooovpd',  # 12 continuous woody stem
        'dYevwooovwooovpd',  # 13
        'dyjvwwwwvwwwwvpd',  # 14
        'dijvvvvvvvvvvvpd',  # 15
        'dYevwwwwvwwwwvpd',  # 16
        'dyevwooovwoKKvpd',  # 17 brass handle K clear
        'djevwooovwoKKvpd',  # 18
        'dievwooovwooovpd',  # 19
        'dYYvwwwwvwwwwvpd',  # 20
        'cyjvvvvvvvvvvpcc',  # 21
        'eijvwwwwvwwwwpee',  # 22
        'bYYvwooovwooovpb',  # 23
        'dyjvwooovwooovpd',  # 24
        'dijvwooovwooovLY',  # 25 tiny low tuft beside right threshold
        'dYYvwwwwvwwwwvyj',  # 26
        'cyjevvvvvvvvvpij',  # 27
        'qijWeeeeeeeeeqji',  # 28 rooted beside stone threshold
        'ppWWWWWWWWWWWqqp',  # 29 bright threshold step clear
        'ppqqqqqqqqqqqppp',  # 30
        'nnpppppppppppnnn',  # 31
    )
    # r: Compact rounded mid-height corner shrub (y=13..30) — distinctly lower than l's tall vine, outer pilaster x=12..15 intact!
    r = (
        'ggggaggggagggvgv',  # 00
        'aaabaaaabaaagbag',  # 01
        'bbbcbbbbcbbgedcg',  # 02
        'ddddddddddceedcg',  # 03 airy upper cream stucco (y=2..12)
        'ddddccddddceedcg',  # 04
        'ddddddddddgcbccg',  # 05
        'ddccddddddceedcg',  # 06
        'ddddddddddceedcg',  # 07
        'dddddbbdddceedcg',  # 08
        'ddddddddddceedcg',  # 09
        'ddddddddddceedcg',  # 10
        'ddccddddddceedcg',  # 11
        'ddddddddddceedcg',  # 12
        'ddddddccLLYeedcg',  # 13 rounded mid-height bush crown
        'dddddddyLYyjedcg',  # 14
        'dddddddyyjjiedcg',  # 15
        'ddbbddLLYjjaedcg',  # 16
        'dddddyYYyyjeedcg',  # 17
        'dddddyyjjyicedcg',  # 18
        'ddddddijYYyeedcg',  # 19
        'dddddLYYyyjeedcg',  # 20
        'cccccyyjjyicbccg',  # 21 crosses dado rail
        'eeeeeijYYyeeedcg',  # 22
        'bbbbLYYyyjicbccg',  # 23
        'dddLLYyyjjyeedcg',  # 24 full garden shrub at right corner base
        'dddyyjjyyjieedcg',  # 25
        'ddccijYYyjicedcg',  # 26
        'cccccyyjjiicbccg',  # 27
        'qqqqqqjjiipWWqpn',  # 28 rooted in stone plinth (outer pilaster x=11..15 intact!)
        'pppppppiiinpqqpn',  # 29
        'ppnppppnppnpqqpn',  # 30
        'nnknnnnknnnppnnk',  # 31
    )
    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l, m, w_pc, d_pc, r)]
    return dot.grid(rows, leg), {}
# <<< cand_wall_ivy_A

# >>> cand_wall_ivy_B
def cand_wall_ivy_B():
    raise NotImplementedError('cand_wall_ivy_B' + " — 그리기 에이전트가 채운다")
# <<< cand_wall_ivy_B

# >>> cand_wall_ivy_C
def cand_wall_ivy_C():
    raise NotImplementedError('cand_wall_ivy_C' + " — 그리기 에이전트가 채운다")
# <<< cand_wall_ivy_C

# >>> cand_band_trim_A
def cand_band_trim_A():
    leg = dot.legend(
        'beodeul-noble',
        a=('stucco', 0), b=('stucco', 1), c=('stucco', 2), d=('stucco', 3), e=('stucco', 4),
        g=('shutter', 6),
        q=('stone', 4), W=('stone', 5),
    )
    # 3x1 (48x16): 100% opaque (Q & A2), classical recessed cream-stucco entablature/frieze band
    # tucked beneath wall.storey's built-in upper stone cornice (zero duplicate grey dentil slab!).
    # Exact pilaster alignment with cand_wall_storey_A:
    #   l: x=0 dark edge g, x=1..3 bright white pilaster eed, x=4 groove a/g
    #   r: x=10 groove c/g, x=11..14 cream/shaded pilaster eedc (x=12..14 edc), x=15 dark edge g
    l = (
        'gccdgggggggggggg',  # 00 smooth top shadow cast by wall.storey's stone cornice
        'geedgaaaaaaaaaaa',  # 01 soft cornice penumbra + sunlit pilaster shaft at x=1..3
        'geedabbbbbbbbbbb',  # 02 warm bevel into recessed cream-stucco frieze
        'geedaddddddddddd',  # 03 upper cream-stucco frieze margin
        'geedaddddddddddd',  # 04 clean warm cream-stucco frieze rail
        'geedadbbbbbbbcdd',  # 05 sleek recessed corner dado panel top inner shadow
        'geedadbcdddddedd',  # 06 recessed panel upper field
        'geedadbcdWWqdedd',  # 07 subtle classical limestone dado medallion top
        'geedadbcdqqcdedd',  # 08 medallion lower bevel
        'geedadbcdddddedd',  # 09 recessed panel lower field
        'geedadceeeeeeedd',  # 10 recessed panel sunlit bottom inner lip
        'geedaddddddddddd',  # 11 lower cream-stucco frieze margin
        'geedaddddddddddd',  # 12
        'geedaccccccccccc',  # 13 thin classical architrave upper necking
        'geeeeeeeeeeeeeee',  # 14 crisp 1px white cream-stucco architrave fillet highlight
        'gccdgbbbbbbbbbbb',  # 15 thin warm architrave base lip into 1F wall.storey below
    )
    m = (
        'gggggggggggggggg',  # 00 col 0 == col 15 on every row (S seam = 0.0!)
        'aaaaaaaaaaaaaaaa',  # 01
        'bbbbbbbbbbbbbbbb',  # 02
        'dddddddddddddddd',  # 03
        'dddddddddddddddd',  # 04
        'ddbbbbbbbbbbbcdd',  # 05 12px centered recessed panel (x=2..13, aligned under window W!)
        'ddbcdddddddddedd',  # 06
        'ddbcddWWqqdddedd',  # 07 centered 4x2 classical limestone dado medallion (x=6..9)
        'ddbcddqqccdddedd',  # 08
        'ddbcdddddddddedd',  # 09
        'ddceeeeeeeeeeedd',  # 10
        'dddddddddddddddd',  # 11
        'dddddddddddddddd',  # 12
        'cccccccccccccccc',  # 13
        'eeeeeeeeeeeeeeee',  # 14
        'bbbbbbbbbbbbbbbb',  # 15
    )
    r = (
        'gggggggggggcbccg',  # 00 smooth top shadow + right pilaster necking
        'aaaaaaaaaaceedcg',  # 01 soft cornice penumbra + right pilaster shaft (x=11..14 eedc, x=15 g)
        'bbbbbbbbbbceedcg',  # 02
        'ddddddddddceedcg',  # 03
        'ddddddddddceedcg',  # 04
        'ddbbbbbbcdceedcg',  # 05 symmetric recessed right corner panel (x=2..8) + pilaster
        'ddbcddddedceedcg',  # 06
        'ddbcWWqdedceedcg',  # 07 centered stone medallion inside right panel
        'ddbcqqcdedceedcg',  # 08
        'ddbcddddedceedcg',  # 09
        'ddceeeeeedceedcg',  # 10
        'ddddddddddceedcg',  # 11
        'ddddddddddceedcg',  # 12
        'ccccccccccceedcg',  # 13
        'eeeeeeeeeeeeedcg',  # 14 crisp 1px architrave fillet meets right pilaster (matches wall.storey y=22!)
        'bbbbbbbbbbgcbccg',  # 15 thin warm architrave base lip into 1F wall.storey below
    )
    rows = [la + ma + ra for la, ma, ra in zip(l, m, r)]
    return dot.grid(rows, leg), {}
# <<< cand_band_trim_A

# >>> cand_band_trim_B
def cand_band_trim_B():
    raise NotImplementedError('cand_band_trim_B' + " — 그리기 에이전트가 채운다")
# <<< cand_band_trim_B

# >>> cand_band_trim_C
def cand_band_trim_C():
    raise NotImplementedError('cand_band_trim_C' + " — 그리기 에이전트가 채운다")
# <<< cand_band_trim_C

# >>> cand_roof_spire_A
def cand_roof_spire_A():
    leg = dot.legend(
        'beodeul-noble',
        z=('roof', 0), a=('roof', 1), b=('roof', 2), c=('roof', 3), d=('roof', 4), e=('roof', 5),
        v=('shutter', 1),
    )
    # 3x4 (48x64): l (16x64 left half of 2-col spire), m (16x64 standalone 1-col turret spire), r (16x64 right half)
    l = (
        '...............e',  # 00
        '...............e',  # 01
        '..............de',  # 02
        '..............cb',  # 03
        '.............dcb',  # 04
        '.............dcb',  # 05
        '............aabb',  # 06
        '............ddcb',  # 07
        '............dccb',  # 08
        '...........adcbb',  # 09
        '...........aazzz',  # 10
        '...........ddccb',  # 11
        '..........addccb',  # 12
        '..........adccbb',  # 13
        '..........aazzbb',  # 14
        '.........adddccb',  # 15
        '.........addccbb',  # 16
        '.........adccbbb',  # 17
        '........aaazzabb',  # 18
        '........addddccb',  # 19
        '........adddccbb',  # 20
        '.......aadccbbbb',  # 21
        '.......aaazzaabb',  # 22
        '.......addddccbb',  # 23
        '......aadddccbbb',  # 24
        '......aadccbbbbb',  # 25
        '......aaazzaabbb',  # 26
        '.....aaddddccbbb',  # 27
        '.....aadddccbbbb',  # 28
        '.....aadccbbbbbb',  # 29
        '....aaaazzaazzbb',  # 30
        '....aaddddccbbbb',  # 31
        '....aadddccbbbbb',  # 32
        '...aaadccbbbbbbb',  # 33
        '...aaaazzaazzbbb',  # 34
        '...aaddddccbbbbb',  # 35
        '..aaadddccbbbbbb',  # 36
        '..aaadccbbbbbbbb',  # 37
        '..aaaazzaazzbbaa',  # 38
        '..aaddddccbbbbbb',  # 39
        '.aaadddccbbbbbbb',  # 40
        '.aaadccbbbbbbbbb',  # 41
        '.aaaazzaazzbbaab',  # 42
        '.aaddddccbbbbbbb',  # 43
        '.aadddccbbbbbbbb',  # 44
        'aaadccbbbbbbbbbb',  # 45
        'aaaazzaazzbbaazz',  # 46
        'aaddddccbbbbbbbb',  # 47
        'aadddccbbbbbbbbb',  # 48
        'aadccbbbbbbbbbbb',  # 49
        'aaazzaazzbbaazzb',  # 50
        'addddccbbbbbbbbb',  # 51
        'adddccbbbbbbbbbb',  # 52
        'adccbbbbbbbaabbb',  # 53
        'aazzaazzbbaazzaa',  # 54
        'adddccbbbbbaabaa',  # 55
        'addccbbbbbaabaaa',  # 56
        'adccbbbbbaabaaaa',  # 57
        'aazzaazzbbaazzaa',  # 58
        'ddccddccccbbbbaa',  # 59 mansard bell flare highlight
        'zzaazzaazzaazzaa',  # 60 flare break
        'bbccbbccbbaabbaa',  # 61 cornice fascia
        'aazzaazzaazzaazz',  # 62 eave shadow
        'zvzvzvzvzvzvzvzv',  # 63 eave soffit
    )
    m = (
        '.......ee.......',  # 00
        '.......ee.......',  # 01
        '.......da.......',  # 02
        '......dcba......',  # 03
        '......dcba......',  # 04
        '......dcaz......',  # 05
        '.....adcbaz.....',  # 06
        '.....ddcbaz.....',  # 07
        '.....dccbaz.....',  # 08
        '.....aazzzz.....',  # 09
        '....addccbaz....',  # 10
        '....addcbaaz....',  # 11
        '....adccbaaz....',  # 12
        '....aazzaazz....',  # 13
        '....ddccbbaaz...',  # 14
        '...addccbaaaz...',  # 15
        '...addcbbaaaz...',  # 16
        '...aaazzaazzz...',  # 17
        '...dddccbbaaz...',  # 18
        '...ddccbbaaaz...',  # 19
        '...dccbbbaaaz...',  # 20
        '..aaazzaazzzzz..',  # 21
        '..adddccbbaaaz..',  # 22
        '..addccbbaaaaz..',  # 23
        '..adccbbbaaaaz..',  # 24
        '..aaazzaazzzzz..',  # 25
        '..ddddccbbaaaz..',  # 26
        '..dddccbbaaaaz..',  # 27
        '..ddccbbbaaaaz..',  # 28
        '.aaaazzaazzzzzz.',  # 29
        '.addddccbbaaaaz.',  # 30
        '.adddccbbaaaaaz.',  # 31
        '.addccbbbaaaaaz.',  # 32
        '.aaaazzaazzzzzz.',  # 33
        '.addddccbbaaaaz.',  # 34
        '.adddccbbbaaaaz.',  # 35
        '.adccbbbbaaaaaz.',  # 36
        '.aaazzaazzzzzzz.',  # 37
        'aaddddccbbaaaaaz',  # 38
        'aadddccbbbaaaaaz',  # 39
        'aadccbbbbaaaaaaz',  # 40
        'aaaazzaazzzzzzzz',  # 41
        'aaddddccbbbaaaaz',  # 42
        'aadddccbbbbaaaaz',  # 43
        'aadccbbbbbaaaaaz',  # 44
        'aaaazzaazzzzzzzz',  # 45
        'adddddccbbbaaaaz',  # 46
        'addddccbbbbaaaaz',  # 47
        'addccbbbbbaaaaaz',  # 48
        'aaaazzaazzzzzzzz',  # 49
        'addddccbbbbaaaaz',  # 50
        'adddccbbbbbaaaaz',  # 51
        'adccbbbbbaaaaaaz',  # 52
        'aaazzaazzzzzzzzz',  # 53
        'adddccbbbbbaaaaz',  # 54
        'addccbbbbbaaaaaz',  # 55
        'adccbbbbbaaaaaaz',  # 56
        'aazzaazzbbaazzzz',  # 57
        'aazzaazzbbaazzzz',  # 58
        'bbccddccbbbaaaaz',  # 59
        'zzaazzaazzaazzzz',  # 60
        'bbccbbccbbaaaaaz',  # 61
        'aazzaazzaazzaazz',  # 62
        'zvzvzvzvzvzvzvzv',  # 63
    )
    r = (
        'a...............',  # 00
        'a...............',  # 01
        'ba..............',  # 02
        'ba..............',  # 03
        'baz.............',  # 04
        'baz.............',  # 05
        'aazz............',  # 06
        'baaz............',  # 07
        'baaz............',  # 08
        'baaaz...........',  # 09
        'zzaaz...........',  # 10
        'baaaz...........',  # 11
        'baaaaz..........',  # 12
        'baaaaz..........',  # 13
        'zzaaaz..........',  # 14
        'bbaaaz..........',  # 15
        'bbaaaaz.........',  # 16
        'baaaaaz.........',  # 17
        'zzaazzzz........',  # 18
        'bbaaaaaz........',  # 19
        'bbaaaaaz........',  # 20
        'baaaaaazz.......',  # 21
        'zzaazaazz.......',  # 22
        'bbaaaaaaz.......',  # 23
        'bbbaaaaaaz......',  # 24
        'bbaaaaaaaz......',  # 25
        'zzaazaazzz......',  # 26
        'bbbaaaaaaaz.....',  # 27
        'bbbaaaaaaaz.....',  # 28
        'bbaaaaaaaaz.....',  # 29
        'zzaazaazzzzz....',  # 30
        'bbbaaaaaaaaz....',  # 31
        'bbbaaaaaaaaz....',  # 32
        'bbaaaaaaaaazz...',  # 33
        'zzaazaazzzzzz...',  # 34
        'bbbaaaaaaaaaz...',  # 35
        'bbbaaaaaaaaazz..',  # 36
        'bbaaaaaaaaaazz..',  # 37
        'zzaazaazzzzzzz..',  # 38
        'bbbaaaaaaaaaaz..',  # 39
        'bbbaaaaaaaaaazz.',  # 40
        'bbaaaaaaaaaaazz.',  # 41
        'zzaazaazzzzzzzz.',  # 42
        'bbbaaaaaaaaaaaz.',  # 43
        'bbbaaaaaaaaaaaz.',  # 44
        'bbaaaaaaaaaaaazz',  # 45
        'zzaazaazzzzzzzzz',  # 46
        'bbbaaaaaaaaaaaaz',  # 47
        'bbbaaaaaaaaaaaaz',  # 48
        'bbaaaaaaaaaaaaaz',  # 49
        'zzaazaazzzzzzzzz',  # 50
        'bbbaaaaaaaaaaaaz',  # 51
        'bbaaaaaaaaaaaaaz',  # 52
        'baaaaaaaaaaaaaaz',  # 53
        'zzaazaazzzzzzzzz',  # 54
        'bbaaaaaaaaaaaaaz',  # 55
        'baaaaaaaaaaaaaaz',  # 56
        'aaaaaaaaaaaaaaaz',  # 57
        'zzaazaazzzzzzzzz',  # 58
        'bbbaaaaaaaaaaaaz',  # 59
        'zzaazzzzzzzzzzzz',  # 60
        'bbaaaaaaaaaaaaaz',  # 61
        'aazzaazzaazzaazz',  # 62
        'zvzvzvzvzvzvzvzv',  # 63
    )
    rows = [la + ma + ra for la, ma, ra in zip(l, m, r)]
    return dot.grid(rows, leg), {}
# <<< cand_roof_spire_A

# >>> cand_roof_spire_B
def cand_roof_spire_B():
    raise NotImplementedError('cand_roof_spire_B' + " — 그리기 에이전트가 채운다")
# <<< cand_roof_spire_B

# >>> cand_roof_spire_C
def cand_roof_spire_C():
    raise NotImplementedError('cand_roof_spire_C' + " — 그리기 에이전트가 채운다")
# <<< cand_roof_spire_C

# >>> cand_gable_front_A
def cand_gable_front_A():
    leg = dot.legend(
        'beodeul-noble',
        z=('roof', 0), a=('roof', 1), b=('roof', 2), c=('roof', 3), d=('roof', 4), e=('roof', 5),
        A=('stucco', 0), B=('stucco', 1), C=('stucco', 2), D=('stucco', 3), E=('stucco', 4),
        u=('shutter', 0), v=('shutter', 1), w=('shutter', 2), r=('shutter', 3), R=('shutter', 4), g=('shutter', 6),
        n=('stone', 2), p=('stone', 3), q=('stone', 4), W=('stone', 5),
        G=('iron', 4), H=('iron', 5),
    )
    # g3: 48x16 at [0,0] (exact 'cbbc'/'baab' column alignment with roof.gf.slope l+k+r!)
    g3 = (
        'zacbbccbbccbbccbcbbccbaebzzbbaabbaabbaabbaabzzaz',  # 00 apex at 23,24 (eb)
        'zabccbbaabbccbbaabccazEWWqzzazzaazzaazzaazzazzzz',  # 01 verge starts stepping out
        'zzabbaabbaabbaabbaazEEAAAAqzzzaazzaazzaazzaazzzz',  # 02
        'zaddccbbccbbccbcaazEEDDAAADqpzbaabbaabbaabbazzaz',  # 03
        'zacbbccbbccbbccaazEDDDDDDDDDqpzbaabbaabbaabazzaz',  # 04
        'zabccbbaabbccbazEEDDDDDqqDDDDqpzazzaazzaazzazzzz',  # 05 oculus stone ring top
        'zzabbaabbaabbzEEDDDDDDqvvqDDDDqpzzaazzaazzaazzzz',  # 06
        'zaddccbbccbazEEDDDDDDqvGHvqDDDDqpzbaabbaabbazzaz',  # 07 oculus glass vent
        'zacbbccbbaazEDDDDDDDDqvuuvqDDDDDqpzbaabbaabazzaz',  # 08
        'zabccbbaazEEDDDDDDDDDqqvvqqDDDDDDqpzazzaazzazzzz',  # 09
        'zzabbaabzEDDDDDDDDDDDDDAAADDDDDDDDqpzzaazzaazzzz',  # 10
        'zaddccaazEEDDDDDCCDDDDDDDDDDCCDDDDDqpzbaabbazzaz',  # 11
        'zacbbazEEDDDDDDDDDDDDDDDDDDDDDDDDDDDqpzbaabazzaz',  # 12
        'zabbaazEEWWWWWWWWWWWWWWWWWWWWWWWWWWWWqqpzzzazzzz',  # 13 classical pediment cornice
        'zzaazzqqEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEqqpzzzzzzz',  # 14 pediment fascia
        'zvzvgvgAggggAggggAggggAggggAggggAggggAvgvzzzzzzv',  # 15 cornice soffit meets wall y=0
    )
    g3_pad = ('................................................',) * 16
    # g4: 64x32 at [3,0] (exact 'cbbc'/'baab' column alignment with roof.gf.slope l+k2+r!)
    g4 = (
        'zacbbccbbccbbccbcbbccbbccbbccbaebzbbaabbaabbaabbbaabbaabbaabzzaz',  # 00 apex at 31,32 (eb)
        'zabccbbaabbccbbaabccbbaabbccazEWqzazzaazzaazzaazazzaazzaazzazzzz',  # 01
        'zzabbaabbaabbaabbabbaabbaabazEEAAqzzaazzaazzaazzzaazzaazzaazzzzz',  # 02
        'zaddccbbccbbccbbcbbccddccbazEEAAAqpzbaabbaabbaabbbaabbaabbaazzaz',  # 03
        'zacbbccbbccbbccbcbbccbbccazEEDDAADqpzbaabbaabbaabbbaabbaabbazzaz',  # 04
        'zabccbbaabbccbbaabccbbaazEEDDDDDDDqpzazzaazzaazzaazazzaazzazzzzz',  # 05
        'zzabbaabbaabbaabbabbaabzEEDDDDDDDDDqpzzaazzaazzaazzzaazzaazzzzzz',  # 06
        'zaddccbbccbbccbbcbbccbazEEDDDDDDDDDDDqpzbaabbaabbaabbbaabbazzazz',  # 07
        'zacbbccbbccbbccbcbbccazEEDDDDDCCDDDDDDqpzbaabbaabbaabbaabbazzazz',  # 08
        'zabccbbaabbccbbaabccazEEDDDDDDDDDDDDDDDqpzazzaazzaazzaazzazzzzzz',  # 09
        'zzabbaabbaabbaabbabazEEDDDDDDDDDWWqqDDDDqpzzaazzaazzaazzaazzzzzz',  # 10 centered attic arch keystone
        'zaddccbbccbbccbbcbbazEEDDDDDDDqqEEEEqqDDDqpzbaabbaabbaabbazzazzz',  # 11
        'zacbbccbbccbbccbcbazEEDDDDDDDqEEAAAAEEqDDDqpzbaabbaabbaabazzazzz',  # 12
        'zabccbbaabbccbbaabzEEDDDDDDDDwRRvHHvrrvADDDDqpzazzaazzaazzazzzzz',  # 13 symmetric shuttered attic window
        'zzabbaabbaabbaabbazEEDDDDDDDDwrrvGHvrwvADDDDDqpzzaazzaazzaazzzzz',  # 14
        'zaddccbbccbbccbcazEEDDDDDDDDDwRRvuuvrrvADDDDDDqpzbaabbaabbazzazz',  # 15
        'zacbbccbbccbbccazEEDDDDCCDDDDwrrvvvvrwvADDDDCCDqpzbaabbaabazzazz',  # 16
        'zabccbbaabbccbazEEDDDDDDDDDDDwRRvGuvrrvADDDDDDDDqpzazzaazzazzzzz',  # 17
        'zzabbaabbaabbazEEDDDDDDDDDDDDwrrvuuvrwvADDDDDDDDDqpzzaazzaazzzzz',  # 18
        'zaddccbbccbcazEEDDDDDDDDDDDDDwwwvvvvwwvADDDDDDDDDDqpzbaabbazzazz',  # 19
        'zacbbccbbccazEEDDDDDDDDDDDDDDWEEEEEEEEqDDDDDDDDDDDDqpzbaabazzazz',  # 20 attic window sill
        'zabccbbaabazEEDDDDDCCDDDDDDDDqqqqqqqqpADDDDDDCCDDDDDqpzazzazzzzz',  # 21
        'zzabbaabbazEEDDDDDDDDDDDDDDDDAgggggggAADDDDDDDDDDDDDDqpzzaazzzzz',  # 22
        'zaddccbcazEEDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDqpzbbzzazz',  # 23
        'zacbbccazEEDDDDDCCDDDDDDDDDDDDDDDCCDDDDDDDDDDDDDCCDDDDDqpzbazzaz',  # 24
        'zabccbazEEDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDqpzazzzz',  # 25
        'zzabbazEEDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDqpzzzzz',  # 26
        'zaddazEECCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCqqpzaz',  # 27
        'zacazEEWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWqqpzz',  # 28 pediment cornice
        'zzazqqEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEqqpzzz',  # 29
        'zzazppppppppppppppppppppppppppppppppppppppppppppppppppppppppnzzz',  # 30
        'zvzvgvgAggggAggggAggggAggggAggggAggggAggggAggggAggggAggggAvgvzzv',  # 31 soffit meets wall y=0
    )
    rows = [a + b for a, b in zip(g3 + g3_pad, g4)]
    return dot.grid(rows, leg), {}
# <<< cand_gable_front_A

# >>> cand_gable_front_B
def cand_gable_front_B():
    raise NotImplementedError('cand_gable_front_B' + " — 그리기 에이전트가 채운다")
# <<< cand_gable_front_B

# >>> cand_gable_front_C
def cand_gable_front_C():
    raise NotImplementedError('cand_gable_front_C' + " — 그리기 에이전트가 채운다")
# <<< cand_gable_front_C

# >>> cand_gable_step_A
def cand_gable_step_A():
    leg = dot.legend(
        'beodeul-noble',
        z=('roof', 0), a=('roof', 1), b=('roof', 2), c=('roof', 3), d=('roof', 4), e=('roof', 5),
        A=('stucco', 0), B=('stucco', 1), C=('stucco', 2), D=('stucco', 3), E=('stucco', 4),
        u=('shutter', 0), v=('shutter', 1), w=('shutter', 2), r=('shutter', 3), R=('shutter', 4), g=('shutter', 6),
        k=('stone', 1), n=('stone', 2), p=('stone', 3), q=('stone', 4), W=('stone', 5),
        G=('iron', 4), H=('iron', 5),
    )
    # g5: 80x32 at [0,0] — y=0..7 continues roof.gf.slope seamlessly; y=8..30 (~22px rise) symmetric crow-step gable,
    # 100% pixel-symmetric 12px shuttered attic casement (x=34..45, center mullion at 39..40), and flush 80px dentil cornice!
    g5_l = (
        'zacbbccbbccbbccbcbbccbbccbbccbbccbbccbb',  # 00 seamless continuation of roof.gf.slope (l+ml+k)
        'zabccbbaabbccbbaabccbbaabbccbbaabbccbba',  # 01
        'zzabbaabbaabbaabbabbaabbaabbaabbaabbaaa',  # 02
        'zaddccbbccbbccbbcbbccddccbbccbbccbbccbc',  # 03
        'zacbbccbbccbbccbcbbccbbccbbccbbccbbccbb',  # 04
        'zabccbbaabbccbbaabccbbaabbccbbaabbccbba',  # 05
        'zzabbaabbaabbaabbabbaabbaabbaabbaabbaaa',  # 06
        'zaddccbbccbbccbbcbbccbbccddccbbccbbccbc',  # 07
        'zacbbccbbccbbccbcbbccbbccbbccbbccbzqWWW',  # 08 apex crow-step cap (y=8, ~22px rise from y=30 eaves!)
        'zabccbbaabbccbbaabccbbaabbccbbaabbzpqqq',  # 09 apex coping fascia
        'zzabbaabbaabbaabbabbaabbaabbaabbaazpAAA',  # 10 apex underside shadow
        'zaddccbbccbbccbbcbbccddccbbWWWWWWWpDDDD',  # 11 step 4 coping (x=28..34)
        'zacbbccbbccbbccbcbbccbbccbbqqqqqqqpDDDD',  # 12
        'zabccbbaabbccbbaabccbbaabbzpAAAAAADDDWW',  # 13 attic window keystone arch top
        'zzabbaabbaabbaabbabbaabbaazpDDDDDDDqqEE',  # 14 window hood fascia (x=35..44)
        'zaddccbbccbbccbbcbbczWWWWWWpDDDDDDqEEAA',  # 15 step 3 coping (x=21..26) + hood shadow
        'zacbbccbbccbbccbcbbczqqqqqqpDDDDDDwRvHH',  # 16 symmetric 12px shuttered casement (34..35 wR, 36 v, 37..38 HH, 39..40 vv)
        'zabccbbaabbccbbaabcczpAAAAADDDDDDDwrvGH',  # 17
        'zzabbaabbaabbaabbabbzpDDDDDCCDDDDDwRvuu',  # 18
        'zaddccbbccbbczWWWWWWpDDDDDDDDDDDDDwrvvv',  # 19 step 2 coping (x=14..19) + transom bar
        'zacbbccbbccbbzqqqqqqpDDDDDDDDDDDDDwRvGu',  # 20
        'zabccbbaabbcczpAAAAADDDDDDDDDDDDDDwrvuu',  # 21
        'zzabbaabbaabbzpDDDDDDDDDCCDDDDDDDDwwvvv',  # 22 window bottom frame
        'zaddcczWWWWWWpDDDDDDDDDDDDDDDDDDDDWEEEE',  # 23 step 1 coping (x=7..12) + projecting stone sill
        'zacbbczqqqqqqpDDDDDDDDDDDDDDDDDDDDqqqqq',  # 24 sill front
        'zabccbzpAAAAADDDDDDCCDDDDDDDDDDDDDAgggg',  # 25 sill cast shadow
        'zzabbazpDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD',  # 26 cream stucco spandrel
        'nWWWWWWpCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC',  # 27 full 80px width! outer eave kneeler + frieze necking
        'nqWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW',  # 28 full 80px stone pediment corona (flush w/ wall.storey!)
        'npEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEE',  # 29 bright cornice highlight
        'gnpnnqpnnqpnnqpnnqpnnqpnnqpnnqpnnqpnnqp',  # 30 4px dentil bed-molding
        'vggvagggggaggggaggggaggggaggggaggggaggg',  # 31 80px cornice soffit meets wall.storey y=0
    )
    g5_m = (
        'eb', 'ez', 'dz', 'eb', 'eb', 'ez', 'dz', 'eb',
        'WW', 'qq', 'AA', 'DD', 'DD', 'qq', 'EE', 'AA',
        'vv', 'vv', 'vv', 'vv', 'vv', 'vv', 'vv', 'EE',
        'qq', 'gg', 'DD', 'CC', 'WW', 'EE', 'nn', 'ga',
    )
    g5_r = (
        'zbbaabbaabbaabbaabbaabbaabbaabbaabbzzaz',  # 00 seamless continuation of roof.gf.slope (k+mr+r)
        'zzazzaazzaazzaazzaazzaazzaazzaazzazzzzz',  # 01
        'zzzzzzaazzaazzaazzaazzaazzaazaazzzzzzzz',  # 02
        'zbbaabbaabbaabbaabbaabbaabbaabbaabbzzaz',  # 03
        'zbbaabbaabbaabbaabbaabbaabbaabbaabbzzaz',  # 04
        'zzazzaazzaazzaazzaazzaazzaazzaazzazzzzz',  # 05
        'zzzzzzaazzaazzaazzaazzaazzaazaazzzzzzzz',  # 06
        'zbbaabbaabbaabbaabbaabbaabbaabbaabbzzaz',  # 07
        'WWpzbaabbaabbaabbaabbaabbaabbaabbabzzaz',  # 08 apex crow-step cap (x=35..44)
        'qqnzazzaazzaazzaazzaazzaazzaazzaazzzzzz',  # 09
        'AAnzzaazzaazzaazzaazzaazzaazaazzzzzzzzz',  # 10
        'DDDDpWWWWWWqzbaabbaabbaabbaabbaabbazzaz',  # 11 step 4 coping (x=45..51)
        'DDDDpqqqqqqnzbaabbaabbaabbaabbaabbazzaz',  # 12
        'qqDDDAAAAAAnzazzaazzaazzaazzaazzazzzzzz',  # 13
        'EEqqDDDDDDDnzzaazzaazzaazzaazaazzzzzzzz',  # 14
        'AAEEqDDDDDDpWWWWWWzbaabbaabbaabbaabzzaz',  # 15 step 3 coping (x=53..58)
        'GuvrwDDDDDDpqqqqqqzbaabbaabbaabbaabzzaz',  # 16 exact mirror (41..42 Gu, 43 v, 44..45 rw)
        'uuvrwDDDDDDAAAAApnzazzaazzaazzaazzazzzz',  # 17
        'uuvrwDDDDDCCDDDDpnzzaazzaazzaazaazzzzzz',  # 18
        'vvvrwDDDDDDDDDDDDDpWWWWWWzbaabbaabbzzaz',  # 19 step 2 coping (x=60..65)
        'uuvrwDDDDDDDDDDDDDpqqqqqqzbaabbaabbzzaz',  # 20
        'GHvrwDDDDDDDDDDDDDAAAAApnzazzaazzazzzzz',  # 21
        'vvvwwDDDDDDDDCCDDDDDDDDpnzzaazzaazzzzzz',  # 22
        'EEEqqDDDDDDDDDDDDDDDDDDDDpWWWWWWzbazzaz',  # 23 step 1 coping (x=67..72)
        'qqqqpDDDDDDDDDDDDDDDDDDDDpqqqqqqzbazzaz',  # 24
        'gggAADDDDDDDDDDCCDDDDDDDDAAAAApnzazzzzz',  # 25
        'DDDDDDDDDDDDDDDDDDDDDDDDDDDDDDpnzzaazzz',  # 26
        'CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCpWWWWWqn',  # 27 full 80px outer kneeler + 1px dark edge n
        'WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWqn',  # 28 full 80px corona
        'EEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEpn',  # 29
        'nqpnnqpnnqpnnqpnnqpnnqpnnqpnnqpnnqpnpng',  # 30
        'ggaggggaggggaggggaggggaggggaggggagggvgv',  # 31
    )
    g5 = tuple(la + ma + ra for la, ma, ra in zip(g5_l, g5_m, g5_r))

    # b5: 80x32 at [5,0] — y=0..7 transparent headroom; straight ^ slope from (x=39..40, y=8) to (x=0, y=30) & (x=79, y=30)
    # (exact 22px drop parallel to g5!), thin 1-2px dark/cream rear roof edge, 42.7% opacity (>=40% Q), continuous 2px ridge!
    b5_l = (
        '.......................................',  # 00 y=0..7 transparent headroom
        '.......................................',  # 01
        '.......................................',  # 02
        '.......................................',  # 03
        '.......................................',  # 04
        '.......................................',  # 05
        '.......................................',  # 06
        '.......................................',  # 07
        '......................................q',  # 08 x_L=38 (center 39..40 apex)
        '....................................pDa',  # 09 x_L=36
        '..................................pDabb',  # 10 x_L=34
        '................................pDaccbc',  # 11 x_L=32
        '..............................pDacbbccb',  # 12 x_L=30
        '.............................pDabccbbaa',  # 13 x_L=29
        '...........................pDaabbaabbaa',  # 14 x_L=27
        '.........................pDaddccbbccbbc',  # 15 x_L=25
        '.......................pDacbbccbbccbbcb',  # 16 x_L=23
        '.....................pDabccbbaabbccbbaa',  # 17 x_L=21
        '....................pDaabbaabbaabbaaaaa',  # 18 x_L=20
        '..................pDaccbbccddccbbccbbcb',  # 19 x_L=18
        '................pDacbbccbbccbbccbbccbbc',  # 20 x_L=16
        '..............pDabccbbaabbccbbaabbccbba',  # 21 x_L=14
        '............pDaabbaabbaabbaabbaabbaaaaa',  # 22 x_L=12
        '...........pDaccbbccbbccddccbbccbbccbbc',  # 23 x_L=11
        '.........pDacbbccbcbbccbbccbbccbbccbbcb',  # 24 x_L=9
        '.......pDabccbbaabccbbaabbccbbaabbccbba',  # 25 x_L=7
        '.....pDaabbaabbabbaabbaabbaabbaabbaaaaa',  # 26 x_L=5
        '....pDaccbbccbcbbccbbccddccbbccbbccbbcb',  # 27 x_L=4
        '..pDacbbccbbcbcbbccbbccbbccbbccbbccbbcb',  # 28 x_L=2
        '.pDabccbbaabbcaabccbbaabbccbbaabbccbbaa',  # 29 x_L=1
        'pDaabbaabbaabbabbaabbaabbaabbaabbaabbaa',  # 30 x_L=0 (outer eave at x=0, y=30 — exact 22px drop!)
        'zaddccbbccbbccbbcbbccbbccddccbbccbbccbc',  # 31 100% opaque, matches l+ml+k y=0 seamlessly
    )
    b5_m = (
        '..', '..', '..', '..', '..', '..', '..', '..',
        'DC', 'ez', 'dz', 'eb', 'eb', 'ez', 'dz', 'eb',
        'eb', 'ez', 'dz', 'eb', 'eb', 'ez', 'dz', 'eb',
        'eb', 'ez', 'dz', 'eb', 'eb', 'ez', 'dz', 'eb',
    )
    b5_r = (
        '.......................................',  # 00
        '.......................................',  # 01
        '.......................................',  # 02
        '.......................................',  # 03
        '.......................................',  # 04
        '.......................................',  # 05
        '.......................................',  # 06
        '.......................................',  # 07
        'p......................................',  # 08 x_R=41
        'zCp....................................',  # 09 x_R=43
        'azzCp..................................',  # 10 x_R=45
        'zbaazCp................................',  # 11 x_R=47
        'zbbaabzCp..............................',  # 12 x_R=49
        'zzazzaazCp.............................',  # 13 x_R=50
        'zzzzzaazzzCp...........................',  # 14 x_R=52
        'zbbaabbaabbzCp.........................',  # 15 x_R=54
        'zbbaabbaabbaazCp.......................',  # 16 x_R=56
        'zzazzaazzaazzaazCp.....................',  # 17 x_R=58
        'zzzzzzaazzaazaazzCp....................',  # 18 x_R=59
        'zbbaabbaabbaabbaabbCp..................',  # 19 x_R=61
        'zbbaabbaabbaabbaabbazCp................',  # 20 x_R=63
        'zzazzaazzaazzaazzaazzazCp..............',  # 21 x_R=65
        'zzzzzzaazzaazzaazaazzaazzCp............',  # 22 x_R=67
        'zbbaabbaabbaabbaabbaabbaazCp...........',  # 23 x_R=68
        'zbbaabbaabbaabbaabbaabbaabbzCp.........',  # 24 x_R=70
        'zzazzaazzaazzaazzaazzaazzaazazCp.......',  # 25 x_R=72
        'zzzzzzaazzaazzaazzaazzaazaazzzzzCp.....',  # 26 x_R=74
        'zbbaabbaabbaabbaabbaabbaabbaabbazCp....',  # 27 x_R=75
        'zbbaabbaabbaabbaabbaabbaabbaabbaabzCp..',  # 28 x_R=77
        'zzazzaazzaazzaazzaazzaazzaazzaazzazzCp.',  # 29 x_R=78
        'zzzzzzaazzaazzaazzaazzaazzaazaazzzzzzCp',  # 30 x_R=79 (outer eave at x=79, y=30!)
        'zbbaabbaabbaabbaabbaabbaabbaabbaabbzzaz',  # 31 100% opaque, matches k+mr+r y=0 seamlessly
    )
    b5 = tuple(la + ma + ra for la, ma, ra in zip(b5_l, b5_m, b5_r))
    rows = [ga + ba for ga, ba in zip(g5, b5)]
    return dot.grid(rows, leg), {}
# <<< cand_gable_step_A

# >>> cand_gable_step_B
def cand_gable_step_B():
    raise NotImplementedError('cand_gable_step_B' + " — 그리기 에이전트가 채운다")
# <<< cand_gable_step_B

# >>> cand_gable_step_C
def cand_gable_step_C():
    raise NotImplementedError('cand_gable_step_C' + " — 그리기 에이전트가 채운다")
# <<< cand_gable_step_C

# >>> cand_roof_gf_slope_A
def cand_roof_gf_slope_A():
    leg = dot.legend(
        'beodeul-noble',
        z=('roof', 0), a=('roof', 1), b=('roof', 2), c=('roof', 3), d=('roof', 4), e=('roof', 5),
    )
    # 7x1 (112x16): 1px-shifted 2pxx2px Beodeul terracotta pantile blocks (col 0 == col 15 on ml & mr -> S seam = 0.0, N = 0.0%!)
    l = (
        'zacbbccbbccbbccb',  # 00
        'zabccbbaabbccbba',  # 01
        'zzabbaabbaabbaab',  # 02 course shadow
        'zaddccbbccbbccbc',  # 03
        'zacbbccbbccbbccb',  # 04
        'zabccbbaabbccbba',  # 05
        'zzabbaabbaabbaab',  # 06 course shadow
        'zaddccbbccbbccbc',  # 07
        'zacbbccbbccbbccb',  # 08
        'zabccbbaabbccbba',  # 09
        'zzabbaabbaabbaab',  # 10 course shadow
        'zaddccbbccbbccbc',  # 11
        'zacbbccbbccbbccb',  # 12
        'zabccbbaabbccbba',  # 13
        'zzabbaabbaabbaab',  # 14 course shadow
        'zaddccbbccbbccbc',  # 15
    )
    ml = (
        'cbbccbbccbbccbbc',  # 00 col 0 == col 15 == 'c'
        'bccbbaabbccbbaab',  # 01 col 0 == col 15 == 'b'
        'abbaabbaabbaabba',  # 02 col 0 == col 15 == 'a'
        'cbbccddccbbccbbc',  # 03 col 0 == col 15 == 'c'
        'cbbccbbccbbccbbc',  # 04
        'bccbbaabbccbbaab',  # 05
        'abbaabbaabbaabba',  # 06
        'cbbccbbccddccbbc',  # 07
        'cbbccbbccbbccbbc',  # 08
        'bccbbaabbccbbaab',  # 09
        'abbaabbaabbaabba',  # 10
        'cbbccddccbbccbbc',  # 11
        'cbbccbbccbbccbbc',  # 12
        'bccbbaabbccbbaab',  # 13
        'abbaabbaabbaabba',  # 14
        'cbbccbbccddccbbc',  # 15
    )
    k = (
        'cbbccbbebzbbaabb',  # 00 ridge at cols 7,8 (eb)
        'bccbbbaezazzaaza',  # 01
        'abbaaaadzzzzzaaz',  # 02 ridge cap joint (dz)
        'cbbccbcebzbbaabb',  # 03
        'cbbccbbebzbbaabb',  # 04
        'bccbbbaezazzaaza',  # 05
        'abbaaaadzzzzzaaz',  # 06
        'cbbccbcebzbbaabb',  # 07
        'cbbccbbebzbbaabb',  # 08
        'bccbbbaezazzaaza',  # 09
        'abbaaaadzzzzzaaz',  # 10
        'cbbccbcebzbbaabb',  # 11
        'cbbccbbebzbbaabb',  # 12
        'bccbbbaezazzaaza',  # 13
        'abbaaaadzzzzzaaz',  # 14
        'cbbccbcebzbbaabb',  # 15
    )
    k2 = (
        'cbbccbbccbbccbbebzbbaabbaabbaabb',  # 00 ridge at cols 15,16 (eb)
        'bccbbaabbccbbbaezazzaazzaazzaaza',  # 01
        'abbaabbaabbaaaadzzzzzzaazzaazaaz',  # 02
        'cbbccddccbbccbcebzbbaabbaabbaabb',  # 03
        'cbbccbbccbbccbbebzbbaabbaabbaabb',  # 04
        'bccbbaabbccbbbaezazzaazzaazzaaza',  # 05
        'abbaabbaabbaaaadzzzzzzaazzaazaaz',  # 06
        'cbbccbbccddccbcebzbbaabbaabbaabb',  # 07
        'cbbccbbccbbccbbebzbbaabbaabbaabb',  # 08
        'bccbbaabbccbbbaezazzaazzaazzaaza',  # 09
        'abbaabbaabbaaaadzzzzzzaazzaazaaz',  # 10
        'cbbccddccbbccbcebzbbaabbaabbaabb',  # 11
        'cbbccbbccbbccbbebzbbaabbaabbaabb',  # 12
        'bccbbaabbccbbbaezazzaazzaazzaaza',  # 13
        'abbaabbaabbaaaadzzzzzzaazzaazaaz',  # 14
        'cbbccbbccddccbcebzbbaabbaabbaabb',  # 15
    )
    mr = (
        'baabbaabbaabbaab',  # 00 col 0 == col 15 == 'b'
        'azzaazzaazzaazza',  # 01 col 0 == col 15 == 'a'
        'zaazzaazzaazzaaz',  # 02 col 0 == col 15 == 'z'
        'baabbaabbaabbaab',  # 03 col 0 == col 15 == 'b'
        'baabbaabbaabbaab',  # 04
        'azzaazzaazzaazza',  # 05
        'zaazzaazzaazzaaz',  # 06
        'baabbaabbaabbaab',  # 07
        'baabbaabbaabbaab',  # 08
        'azzaazzaazzaazza',  # 09
        'zaazzaazzaazzaaz',  # 10
        'baabbaabbaabbaab',  # 11
        'baabbaabbaabbaab',  # 12
        'azzaazzaazzaazza',  # 13
        'zaazzaazzaazzaaz',  # 14
        'baabbaabbaabbaab',  # 15
    )
    r = (
        'baabbaabbaabzzaz',  # 00
        'azzaazzaazzazzzz',  # 01
        'zaazzaazzaazzzzz',  # 02
        'baabbaabbaabzzaz',  # 03
        'baabbaabbaabzzaz',  # 04
        'azzaazzaazzazzzz',  # 05
        'zaazzaazzaazzzzz',  # 06
        'baabbaabbaabzzaz',  # 07
        'baabbaabbaabzzaz',  # 08
        'azzaazzaazzazzzz',  # 09
        'zaazzaazzaazzzzz',  # 10
        'baabbaabbaabzzaz',  # 11
        'baabbaabbaabzzaz',  # 12
        'azzaazzaazzazzzz',  # 13
        'zaazzaazzaazzzzz',  # 14
        'baabbaabbaabzzaz',  # 15
    )
    rows = [la + mla + ka + k2a + mra + ra for la, mla, ka, k2a, mra, ra in zip(l, ml, k, k2, mr, r)]
    return dot.grid(rows, leg), {}
# <<< cand_roof_gf_slope_A

# >>> cand_roof_gf_slope_B
def cand_roof_gf_slope_B():
    raise NotImplementedError('cand_roof_gf_slope_B' + " — 그리기 에이전트가 채운다")
# <<< cand_roof_gf_slope_B

# >>> cand_roof_gf_slope_C
def cand_roof_gf_slope_C():
    raise NotImplementedError('cand_roof_gf_slope_C' + " — 그리기 에이전트가 채운다")
# <<< cand_roof_gf_slope_C

# >>> cand_roof_gf_back_A
def cand_roof_gf_back_A():
    leg = dot.legend(
        'beodeul-noble',
        z=('roof', 0), a=('roof', 1), b=('roof', 2), c=('roof', 3), d=('roof', 4), e=('roof', 5),
    )
    # b4: 64x32 at [0,0] (exact 'cbbc'/'baab' column alignment with l+k2+r!)
    b4_l = (
        '..............................a',  # 00 (31 chars)
        '.............................ad',  # 01
        '............................adc',  # 02
        '...........................adcb',  # 03
        '..........................addcb',  # 04
        '.........................addccb',  # 05
        '........................aaabbaa',  # 06
        '.......................addccbbc',  # 07
        '......................addccbbcb',  # 08
        '.....................addccbbaab',  # 09
        '....................aaabbaabbaa',  # 10
        '...................addccddccbbc',  # 11
        '..................addccbbccbbcb',  # 12
        '.................addccbbaabbccb',  # 13
        '................aaabbaabbaabbaa',  # 14
        '...............addccbbccddccbbc',  # 15
        '..............addccbbccbbccbbcb',  # 16
        '.............addccbbaabbccbbbaa',  # 17
        '............aaabbaabbaabbaaaaaa',  # 18
        '...........addccddccbbccddccbbc',  # 19
        '..........addccbbccbbccbbccbbcb',  # 20
        '.........addccbbaabbccbbaabbccb',  # 21
        '........aaabbaabbaabbaabbaaaaaa',  # 22
        '.......addccbbccbbccbbccddccbbc',  # 23
        '......addcbbccbbccbcbbccbbccbbc',  # 24
        '.....addbccbbaabbccbabccbbaabbb',  # 25
        '....aaabbaabbaabbaabbabbaabbaaa',  # 26
        '...addccbbccbbccbbcbbccddccbbcb',  # 27
        '..addcbbccbbccbbccbcbbccbbccbbc',  # 28
        '.addbccbbaabbccbbaabccbbaabbccb',  # 29
        '.zabbaabbaabbaabbabbaabbaabbaaa',  # 30
        'zaddccbbccbbccbbcbbccbbccddccbc',  # 31 matches l+k2!
    )
    b4_m = (
        'eb', 'eb', 'dz', 'eb', 'eb', 'ez', 'dz', 'eb',
        'eb', 'ez', 'dz', 'eb', 'eb', 'ez', 'dz', 'eb',
        'eb', 'ez', 'dz', 'eb', 'eb', 'ez', 'dz', 'eb',
        'eb', 'ez', 'dz', 'eb', 'eb', 'ez', 'dz', 'eb',
    )
    b4_r = (
        'z..............................',  # 00 (31 chars)
        'azz............................',  # 01
        'zazz...........................',  # 02
        'zbazz..........................',  # 03
        'zbaazz.........................',  # 04
        'zzazzz.........................',  # 05
        'zzzzzazz.......................',  # 06
        'zbbaabbzz......................',  # 07
        'zbbaabbaazz....................',  # 08
        'zzazzaazzzz....................',  # 09
        'zzzzzzaazzzz...................',  # 10
        'zbbaabbaabbzz..................',  # 11
        'zbbaabbaabbaazz................',  # 12
        'zzazzaazzaazzzz................',  # 13
        'zzzzzzaazzaazzzz...............',  # 14
        'zbbaabbaabbaabbzz..............',  # 15
        'zbbaabbaabbaabbaazz............',  # 16
        'zzazzaazzaazzaazzzz............',  # 17
        'zzzzzzaazzaazaazzzzz...........',  # 18
        'zbbaabbaabbaabbaabbzz..........',  # 19
        'zbbaabbaabbaabbaabbaazz........',  # 20
        'zzazzaazzaazzaazzaazzzz........',  # 21
        'zzzzzzaazzaazaazaazzzzzz.......',  # 22
        'zbbaabbaabbaabbaabbaabbzz......',  # 23
        'zbbaabbaabbaabbaabbaabbaazz....',  # 24
        'zzazzaazzaazzaazzaazzaazzzz....',  # 25
        'zzzzzzaazzaazaazaazzaazzzzzz...',  # 26
        'zbbaabbaabbaabbbaabbaabbaabzzaz',  # 27
        'zbbaabbaabbaabbbaabbaabbaabzzaz',  # 28
        'zzazzaazzaazzaazazzaazzaazzazzz',  # 29
        'zzzzzzaazzaazaazazzaazzaazzazzz',  # 30
        'zbbaabbaabbaabbbaabbaabbaabzzaz',  # 31 matches k2+r!
    )
    b4 = tuple(la + ma + ra for la, ma, ra in zip(b4_l, b4_m, b4_r))

    # v3: 48x16 at [4,0] (exact 'cbbc'/'baab' column alignment with l+k+r!)
    v3_l = (
        '......................z',  # 00 (23 chars)
        '....................zdc',  # 01
        '...................zaaa',  # 02
        '.................zdccbc',  # 03
        '................zcbbccb',  # 04
        '..............zabccbbba',  # 05
        '.............zabbaabbaa',  # 06
        '...........zddccbbccbbc',  # 07
        '..........zcbbccbbccbbc',  # 08
        '........zabccbbaabbccbb',  # 09
        '.......zabbaabbaabbaaaa',  # 10
        '.....zddccbbccbbcbbccbc',  # 11
        '....zcbbccbbccbbcbbccbb',  # 12
        '..zabccbbaabbccbabccbbb',  # 13
        '.zabbaabbaabbaabbabbaaa',  # 14
        'zaddccbbccbbccbbcbbccbc',  # 15 matches l+k!
    )
    v3_m = (
        'eb', 'ez', 'dz', 'eb',
        'eb', 'ez', 'dz', 'eb',
        'eb', 'ez', 'dz', 'eb',
        'eb', 'ez', 'dz', 'eb',
    )
    v3_r = (
        'z......................',  # 00 (23 chars)
        'zaz....................',  # 01
        'zzzz...................',  # 02
        'zbaaz..................',  # 03
        'zbbaazz................',  # 04
        'zzazzzz................',  # 05
        'zzzzzaazz..............',  # 06
        'zbbaabbaazz............',  # 07
        'zbbaabbaabbzz..........',  # 08
        'zzazzaazaazzz..........',  # 09
        'zzzzzaazaazzzzz........',  # 10
        'zbbaabbaabbaabbzz......',  # 11
        'zbbaabbaabbaabbaazz....',  # 12
        'zzazzaazaazzaazzazzz...',  # 13
        'zzzzzaazaazzaazzazzzz..',  # 14
        'zbbaabbaabbaabbaabbzzaz',  # 15 matches k+r!
    )
    v3 = tuple(la + ma + ra for la, ma, ra in zip(v3_l, v3_m, v3_r))
    v3_pad = ('................................................',) * 16
    rows = [ba + va for ba, va in zip(b4, v3 + v3_pad)]
    return dot.grid(rows, leg), {}
# <<< cand_roof_gf_back_A

# >>> cand_roof_gf_back_B
def cand_roof_gf_back_B():
    raise NotImplementedError('cand_roof_gf_back_B' + " — 그리기 에이전트가 채운다")
# <<< cand_roof_gf_back_B

# >>> cand_roof_gf_back_C
def cand_roof_gf_back_C():
    raise NotImplementedError('cand_roof_gf_back_C' + " — 그리기 에이전트가 채운다")
# <<< cand_roof_gf_back_C

# >>> cand_roof_lean_side_A
def cand_roof_lean_side_A():
    leg = dot.legend(
        'beodeul-noble',
        z=('roof', 0), a=('roof', 1), b=('roof', 2), c=('roof', 3),
        A=('stucco', 0), B=('stucco', 1), C=('stucco', 2), D=('stucco', 3), E=('stucco', 4),
        v=('shutter', 1), g=('shutter', 6),
        k=('stone', 1), n=('stone', 2), p=('stone', 3), q=('stone', 4), W=('stone', 5),
    )
    # 7x1 (112x16): lb2 (2x1), hi (1x1), m (1x1), lo (1x1), lf2 (2x1)
    # lb2: exact x'=31-x silhouette mirror of lean.left:lb2 (5px top headroom y=0..4, 47.5% opacity), warm shaded terracotta!
    lb2 = (
        '................................',  # 00 5px transparent top headroom (y=0..4)
        '................................',  # 01
        '................................',  # 02
        '................................',  # 03
        '................................',  # 04
        'czbaabzz........................',  # 05 8px apex tucked against hall
        'bzazzaazzzz.....................',  # 06 11px
        'cbbaabbaabbazz..................',  # 07 14px
        'czbaabbaabbaabbzz...............',  # 08 17px
        'bzazzaazzaazzaazzzzz............',  # 09 20px
        'bzzaazzaazzaazzaazaazzz.........',  # 10 23px
        'czbaabbaabbaabbabbaabbaazz......',  # 11 26px
        'cbbaabbaabbaabbbaabbaabbaabzz...',  # 12 29px
        'bzazzaazzaazzaazazzaazzaazzazzz.',  # 13 31px
        'bzzaazzaazzaazzazaazzaazzaazzzzz',  # 14 32px
        'czbaabbaabbaabbabaabbaabbaabbaza',  # 15 matches hi+lo y=0 seamlessly
    )
    hi = (
        'cbbaabbaabbaabab',  # 00 leftmost 2px flashing tuck against hall
        'bzazzaazzaazzaaa',  # 01
        'bzzaazzaazzaazzz',  # 02
        'czbaabbaabbaabab',  # 03
        'cbbaabbaabbaabab',  # 04
        'bzazzaazzaazzaaa',  # 05
        'bzzaazzaazzaazzz',  # 06
        'czbaabbaabbaabab',  # 07
        'cbbaabbaabbaabab',  # 08
        'bzazzaazzaazzaaa',  # 09
        'bzzaazzaazzaazzz',  # 10
        'czbaabbaabbaabab',  # 11
        'cbbaabbaabbaabab',  # 12
        'bzazzaazzaazzaaa',  # 13
        'bzzaazzaazzaazzz',  # 14
        'czbaabbaabbaabab',  # 15
    )
    m = (
        'baabbaabbaabbaab',  # 00 col 0 == col 15 -> S seam = 0.0
        'azzaazzaazzaazza',  # 01
        'zaazzaazzaazzaaz',  # 02
        'baabbaabbaabbaab',  # 03
        'baabbaabbaabbaab',  # 04
        'azzaazzaazzaazza',  # 05
        'zaazzaazzaazzaaz',  # 06
        'baabbaabbaabbaab',  # 07
        'baabbaabbaabbaab',  # 08
        'azzaazzaazzaazza',  # 09
        'zaazzaazzaazzaaz',  # 10
        'baabbaabbaabbaab',  # 11
        'baabbaabbaabbaab',  # 12
        'azzaazzaazzaazza',  # 13
        'zaazzaazzaazzaaz',  # 14
        'baabbaabbaabbaab',  # 15
    )
    lo = (
        'baabbaabbaabbaza',  # 00 outer right 2px eave overhang above R inset=2 (mirrors lean.left:lo!)
        'azzaazzaazzaazzz',  # 01
        'zaazzaazzaazzazz',  # 02
        'baabbaabbaabbaza',  # 03
        'baabbaabbaabbaza',  # 04
        'azzaazzaazzaazzz',  # 05
        'zaazzaazzaazzazz',  # 06
        'baabbaabbaabbaza',  # 07
        'baabbaabbaabbaza',  # 08
        'azzaazzaazzaazzz',  # 09
        'zaazzaazzaazzazz',  # 10
        'baabbaabbaabbaza',  # 11
        'baabbaabbaabbaza',  # 12
        'azzaazzaazzaazzz',  # 13
        'zaazzaazzaazzazz',  # 14
        'baabbaabbaabbaza',  # 15
    )
    # lf2: 32x16 — exact x'=31-x architectural mirror-twin of lean.left:lf2!
    # Cornice at y=9..15 spans x=0..29 (flush with R pilaster ending at x=29, 2px eave tip at x=30..31), 4px dentil rhythm!
    lf2 = (
        'czbaabbaabbaabbabaabbaabbaabbaza',  # 00 32px roof (matches hi+lo y=15)
        'ApqqWEzbbaabbaabbaabbaabbaabbaza',  # 01 raking cornice trim + 25px shaded roof
        'ACDAAqqWEzazzaazzaazzaazzaazzazz',  # 02 22px roof
        'ACDDDDAAqqWEzzaazzaazzaazzaazzzz',  # 03 19px roof
        'ACDDDDDDDAAqqWEzbaabbaabbaabbaza',  # 04 16px roof
        'ACDDDDCCDDDDAAqqWEzaazzaazzaazzz',  # 05 13px roof
        'ACDDDDDDDDDDDDDAAqqWEzaazzaazzzz',  # 06 10px roof
        'ACDCCDDDDDDCCDDDDAAqqWEzbaabbaza',  # 07 7px roof
        'pqCCCCCCCCCCCCCCCCCCCCAqqWEzbazz',  # 08 frieze necking + 4px roof
        'qEEEEEEEEEEEEEEEEEEEEEEEEEEEEqza',  # 09 30px cornice top highlight (x=0..29) + 2px eave
        'WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWzz',  # 10 30px stone corona nose + 2px eave
        'qqqqqqqqqqqqqqqqqqqqqqqqqqqqqpzz',  # 11 30px stone fascia + 2px eave
        'pppppppppppppppppppppppppppppnza',  # 12 30px stone bed-mold lip + 2px eave
        'nqpnnqpnnqpnnqpnnqpnnqpnnqpnnqzz',  # 13 30px symmetric 4px dentils + 2px eave
        'nggggggggggggggggggggggggggggnzz',  # 14 30px deep cornice shadow + 2px eave
        'vggggaggggaggggaggggaggggagggvvz',  # 15 soffit meets wall.storey M R y=0
    )
    rows = [lba + hia + ma + loa + lfa for lba, hia, ma, loa, lfa in zip(lb2, hi, m, lo, lf2)]
    return dot.grid(rows, leg), {}
# <<< cand_roof_lean_side_A

# >>> cand_roof_lean_side_B
def cand_roof_lean_side_B():
    raise NotImplementedError('cand_roof_lean_side_B' + " — 그리기 에이전트가 채운다")
# <<< cand_roof_lean_side_B

# >>> cand_roof_lean_side_C
def cand_roof_lean_side_C():
    raise NotImplementedError('cand_roof_lean_side_C' + " — 그리기 에이전트가 채운다")
# <<< cand_roof_lean_side_C

# >>> cand_extra_chimney_A
def cand_extra_chimney_A():
    leg = dot.legend(
        'beodeul-noble',
        z=('roof', 0),
        C=('stucco', 2), D=('stucco', 3), E=('stucco', 4),
        g=('shutter', 6),
        S=('stone', 0), k=('stone', 1), n=('stone', 2), p=('stone', 3), q=('stone', 4), W=('stone', 5),
    )
    # 1x2 (16x32): Contrasting cream-stone & grey-mortar ashlar chimney + dark slate outline (n left, kS right)
    # + stepped 12px dark lead/slate roof-flashing base collar (y=27..30) for crisp separation on orange mansard tiles!
    rows = [
        '................',  # 00 transparent upper corners (Q)
        '................',  # 01
        '...nEEWWWWqqn...',  # 02 sunlit stone cap back rim
        '..nWqSSSSSSpkn..',  # 03 visible 3/4 cap top surface + dark recessed flue!
        '..nWqSSSSSSkSn..',  # 04 flue depth
        '..nEEWWWWWWqkn..',  # 05 crisp stone cap front rim
        '..nqqqqqqqqpkS..',  # 06 stone cap front fascia
        '...npnnnnnnkS...',  # 07 cap underside necking shadow
        '...nWDpDDqpkS...',  # 08 staggered cream-stone ashlar blocks + grey mortar joint
        '...nDDpDDqpkS...',  # 09
        '...npnppnnpkS...',  # 10 grey horizontal mortar course
        '...nDDWWqppkS...',  # 11 staggered ashlar course
        '...nDDDDqppkS...',  # 12
        '...nppnpnnpkS...',  # 13 grey horizontal mortar course
        '...nWDpDDqpkS...',  # 14
        '...nDDpDDqpkS...',  # 15
        '...nkkkkkkkkS...',  # 16 dark stone necking ring (F gate top_mean - edge_mean >> 12!)
        '...nWWqqppnkS...',  # 17 stringcourse drip molding
        '...nDDWWqppkS...',  # 18 lower staggered cream-stone ashlar shaft
        '...nDDDDqppkS...',  # 19
        '...nppnpnnpkS...',  # 20 grey mortar course
        '...nWDpDDqpkS...',  # 21
        '...nDDpDDqpkS...',  # 22
        '...npnppnnpkS...',  # 23 grey mortar course
        '...nDDWWqppkS...',  # 24
        '...nDDDDqppkS...',  # 25
        '...nppnpnnpkS...',  # 26
        '..npqqqqppnnkS..',  # 27 stepped stone/lead counter-flashing rim (12px wide)
        '..nkgnnnnkkkSS..',  # 28 dark slate/lead roof-flashing collar
        '..nkkkSSSSSSzz..',  # 29 deep dark flashing apron + roof contact shadow
        '...kSSSSSSSSz...',  # 30 grounded dark flashing collar base (100% on roof_px at ay=0 & ay=-1!)
        '................',  # 31
    ]
    return dot.grid(rows, leg), {}
# <<< cand_extra_chimney_A

# >>> cand_extra_chimney_B
def cand_extra_chimney_B():
    raise NotImplementedError('cand_extra_chimney_B' + " — 그리기 에이전트가 채운다")
# <<< cand_extra_chimney_B

# >>> cand_extra_chimney_C
def cand_extra_chimney_C():
    raise NotImplementedError('cand_extra_chimney_C' + " — 그리기 에이전트가 채운다")
# <<< cand_extra_chimney_C


CANDIDATES = {
    'roof.mansard': {'A': cand_roof_mansard_A, 'B': cand_roof_mansard_B, 'C': cand_roof_mansard_C},
    'wall.storey': {'A': cand_wall_storey_A, 'B': cand_wall_storey_B, 'C': cand_wall_storey_C},
    'wall.ivy': {'A': cand_wall_ivy_A, 'B': cand_wall_ivy_B, 'C': cand_wall_ivy_C},
    'band.trim': {'A': cand_band_trim_A, 'B': cand_band_trim_B, 'C': cand_band_trim_C},
    'roof.spire': {'A': cand_roof_spire_A, 'B': cand_roof_spire_B, 'C': cand_roof_spire_C},
    'gable.front': {'A': cand_gable_front_A, 'B': cand_gable_front_B, 'C': cand_gable_front_C},
    'gable.step': {'A': cand_gable_step_A, 'B': cand_gable_step_B, 'C': cand_gable_step_C},
    'roof.gf.slope': {'A': cand_roof_gf_slope_A, 'B': cand_roof_gf_slope_B, 'C': cand_roof_gf_slope_C},
    'roof.gf.back': {'A': cand_roof_gf_back_A, 'B': cand_roof_gf_back_B, 'C': cand_roof_gf_back_C},
    'roof.lean.side': {'A': cand_roof_lean_side_A, 'B': cand_roof_lean_side_B, 'C': cand_roof_lean_side_C},
    'extra.chimney': {'A': cand_extra_chimney_A, 'B': cand_extra_chimney_B, 'C': cand_extra_chimney_C},
}
