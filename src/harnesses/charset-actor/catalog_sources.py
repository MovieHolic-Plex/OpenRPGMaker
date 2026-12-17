"""Freeze the editor's bundled walking references without changing sealed pixel tools."""
import hashlib
import json
import re
import shutil
import uuid
from datetime import datetime
from pathlib import Path

from PIL import Image
import chr as C
import harness as H
import motion as M
import recipes as R

CATALOG_FILES = ('charsetCatalog.ts', 'easyrpgRtp.ts', 'scarloxyPack.ts',
                 'farmingSprites.ts', 'oprnMonsterCharsets.ts', 'harnessMonsterArt.ts',
                 'harnessMonsterBundle.json', 'wizardingCharsets.ts',
                 'wizardingCharsets.json', 'heroesCharsets.ts', 'heroesCharsets.json', 'fantasyPeopleCharsets.ts', 'fantasyPeopleCharsets.json', 'modernCharsets.ts', 'modernCharsets.json', 'modernSchoolCharsets.ts', 'modernSchoolCharsets.json', 'modernCityCharsets.ts', 'modernCityCharsets.json', 'fantasyCrowdCharsets.ts', 'fantasyCrowdCharsets.json', 'fantasyRealmsCharsets.ts', 'fantasyRealmsCharsets.json', 'themeCrowdCharsets.ts', 'themeCrowdCharsets.json', 'scarloxyPeopleCharsets.ts', 'scarloxyPeopleCharsets.json', 'undeadCharsets.ts', 'undeadCharsets.json', 'actorPosesCharsets.ts', 'astraMasterCharsets.ts', 'astraMasterCharsets.json', 'sharedCharacterGraphics.json')
WALKING_GROUPS = {'Actor', 'People', 'Monster', 'Animal', 'Scarloxy', 'Farm', 'Template'}


def wizarding_catalog(directory):
    """Read the baked wizarding sheets. The count lives in the roster, the shape in the template."""
    source = (directory / 'wizardingCharsets.ts').read_text()
    block = source.split('export const WIZARDING_CHARSET_ASSETS', 1)
    if len(block) != 2:
        raise ValueError('마법 학교 캐릭터 원본 목록을 찾을 수 없습니다')
    body = block[1].split('satisfies', 1)[0]
    fields = dict(re.findall(r'(\w+):\s*`([^`]*)`', body))
    group = re.search(r'group:\s*"([^"]+)"', body)
    count = json.loads((directory / 'wizardingCharsets.json').read_text()).get('sheets')
    if not group or not isinstance(count, int) or count < 1 or not all(fields.get(key) and '${n}' in fields[key] for key in ('id', 'name', 'path', 'textureKey')):
        raise ValueError('마법 학교 캐릭터 원본 목록 형식을 읽을 수 없습니다')
    return [dict(id=fields['id'].replace('${n}', str(number)),
                 name=fields['name'].replace('${n}', str(number)),
                 path=fields['path'].replace('${n}', str(number)),
                 textureKey=fields['textureKey'].replace('${n}', str(number)),
                 group=group[1]) for number in range(1, count + 1)]


def heroes_catalog(directory):
    """Baked CT/FF6 hero chip sheets (pick-6 adoption). Count lives in the roster, shape in the template."""
    source = (directory / 'heroesCharsets.ts').read_text()
    block = source.split('export const HEROES_CHARSET_ASSETS', 1)
    if len(block) != 2:
        raise ValueError('직업 인물 캐릭터 원본 목록을 찾을 수 없습니다')
    body = block[1].split('satisfies', 1)[0]
    fields = dict(re.findall(r'(\w+):\s*`([^`]*)`', body))
    group = re.search(r'group:\s*"([^"]+)"', body)
    count = json.loads((directory / 'heroesCharsets.json').read_text()).get('sheets')
    if not group or not isinstance(count, int) or count < 1 or not all(fields.get(key) and '${n}' in fields[key] for key in ('id', 'name', 'path', 'textureKey')):
        raise ValueError('직업 인물 캐릭터 원본 목록 형식을 읽을 수 없습니다')
    return [dict(id=fields['id'].replace('${n}', str(number)),
                 name=fields['name'].replace('${n}', str(number)),
                 path=fields['path'].replace('${n}', str(number)),
                 textureKey=fields['textureKey'].replace('${n}', str(number)),
                 group=group[1]) for number in range(1, count + 1)]


def fantasy_people_catalog(directory):
    """Baked EasyRPG RTP-derived fantasy occupation/town people chip sheets. Count lives in the roster."""
    source = (directory / 'fantasyPeopleCharsets.ts').read_text()
    block = source.split('export const FANTASY_PEOPLE_CHARSET_ASSETS', 1)
    if len(block) != 2:
        raise ValueError('판타지 직업 인물 캐릭터 원본 목록을 찾을 수 없습니다')
    body = block[1].split('satisfies', 1)[0]
    fields = dict(re.findall(r'(\w+):\s*`([^`]*)`', body))
    group = re.search(r'group:\s*"([^"]+)"', body)
    count = json.loads((directory / 'fantasyPeopleCharsets.json').read_text()).get('sheets')
    if not group or not isinstance(count, int) or count < 1 or not all(fields.get(key) and '${n}' in fields[key] for key in ('id', 'name', 'path', 'textureKey')):
        raise ValueError('판타지 직업 인물 캐릭터 원본 목록 형식을 읽을 수 없습니다')
    return [dict(id=fields['id'].replace('${n}', str(number)),
                 name=fields['name'].replace('${n}', str(number)),
                 path=fields['path'].replace('${n}', str(number)),
                 textureKey=fields['textureKey'].replace('${n}', str(number)),
                 group=group[1]) for number in range(1, count + 1)]


def modern_catalog(directory):
    """Baked modern romance chip sheets. Count lives in the roster, shape in the template."""
    source = (directory / 'modernCharsets.ts').read_text()
    block = source.split('export const MODERN_CHARSET_ASSETS', 1)
    if len(block) != 2:
        raise ValueError('현대 인물 캐릭터 원본 목록을 찾을 수 없습니다')
    body = block[1].split('satisfies', 1)[0]
    fields = dict(re.findall(r'(\w+):\s*`([^`]*)`', body))
    group = re.search(r'group:\s*"([^"]+)"', body)
    count = json.loads((directory / 'modernCharsets.json').read_text()).get('sheets')
    if not group or not isinstance(count, int) or count < 1 or not all(fields.get(key) and '${n}' in fields[key] for key in ('id', 'name', 'path', 'textureKey')):
        raise ValueError('현대 인물 캐릭터 원본 목록 형식을 읽을 수 없습니다')
    return [dict(id=fields['id'].replace('${n}', str(number)),
                 name=fields['name'].replace('${n}', str(number)),
                 path=fields['path'].replace('${n}', str(number)),
                 textureKey=fields['textureKey'].replace('${n}', str(number)),
                 group=group[1]) for number in range(1, count + 1)]


def scarloxy_people_catalog(directory):
    """Baked Scarloxy People variant chip sheets (scarloxy-people family). Count lives in the roster, shape in the template."""
    source = (directory / 'scarloxyPeopleCharsets.ts').read_text()
    block = source.split('export const SCARLOXY_PEOPLE_CHARSET_ASSETS', 1)
    if len(block) != 2:
        raise ValueError('Scarloxy 변형 인물 캐릭터 원본 목록을 찾을 수 없습니다')
    body = block[1].split('satisfies', 1)[0]
    fields = dict(re.findall(r'(\w+):\s*`([^`]*)`', body))
    group = re.search(r'group:\s*"([^"]+)"', body)
    count = json.loads((directory / 'scarloxyPeopleCharsets.json').read_text()).get('sheets')
    if not group or not isinstance(count, int) or count < 1 or not all(fields.get(key) and '${n}' in fields[key] for key in ('id', 'name', 'path', 'textureKey')):
        raise ValueError('Scarloxy 변형 인물 캐릭터 원본 목록 형식을 읽을 수 없습니다')
    return [dict(id=fields['id'].replace('${n}', str(number)),
                 name=fields['name'].replace('${n}', str(number)),
                 path=fields['path'].replace('${n}', str(number)),
                 textureKey=fields['textureKey'].replace('${n}', str(number)),
                 group=group[1]) for number in range(1, count + 1)]


def _numbered_charset_catalog(directory, ts_name, json_name, const_name, err_label):
    source = (directory / ts_name).read_text()
    block = source.split(f'export const {const_name}', 1)
    if len(block) != 2:
        raise ValueError(f'{err_label} 캐릭터 원본 목록을 찾을 수 없습니다')
    body = block[1].split('satisfies', 1)[0]
    fields = dict(re.findall(r'(\w+):\s*`([^`]*)`', body))
    group = re.search(r'group:\s*"([^"]+)"', body)
    count = json.loads((directory / json_name).read_text()).get('sheets')
    if not group or not isinstance(count, int) or count < 1 or not all(fields.get(key) and '${n}' in fields[key] for key in ('id', 'name', 'path', 'textureKey')):
        raise ValueError(f'{err_label} 캐릭터 원본 목록 형식을 읽을 수 없습니다')
    return [dict(id=fields['id'].replace('${n}', str(number)),
                 name=fields['name'].replace('${n}', str(number)),
                 path=fields['path'].replace('${n}', str(number)),
                 textureKey=fields['textureKey'].replace('${n}', str(number)),
                 group=group[1]) for number in range(1, count + 1)]


def undead_catalog(directory):
    """Baked EasyRPG RTP-derived zombie & undead chip sheets (oprn-creature family). Count lives in the roster."""
    return _numbered_charset_catalog(directory, 'undeadCharsets.ts', 'undeadCharsets.json', 'UNDEAD_CHARSET_ASSETS', '좀비·언데드')


def modern_school_catalog(directory):
    return _numbered_charset_catalog(directory, 'modernSchoolCharsets.ts', 'modernSchoolCharsets.json', 'MODERN_SCHOOL_CHARSET_ASSETS', '현대 학원')


def modern_city_catalog(directory):
    return _numbered_charset_catalog(directory, 'modernCityCharsets.ts', 'modernCityCharsets.json', 'MODERN_CITY_CHARSET_ASSETS', '현대 도시')


def fantasy_crowd_catalog(directory):
    return _numbered_charset_catalog(directory, 'fantasyCrowdCharsets.ts', 'fantasyCrowdCharsets.json', 'FANTASY_CROWD_CHARSET_ASSETS', '판타지 군중')


def fantasy_realms_catalog(directory):
    return _numbered_charset_catalog(directory, 'fantasyRealmsCharsets.ts', 'fantasyRealmsCharsets.json', 'FANTASY_REALMS_CHARSET_ASSETS', '판타지 확장')


def theme_crowd_catalog(directory):
    return _numbered_charset_catalog(directory, 'themeCrowdCharsets.ts', 'themeCrowdCharsets.json', 'THEME_CROWD_CHARSET_ASSETS', '테마 군중')


def joseon_catalog(directory):
    """JoseonBaram1..N human sheets + BaramMonsters1..M field monster sheets (joseonCharsets.ts)."""
    data = json.loads((directory / 'joseonCharsets.json').read_text())
    human_count = data.get('sheets') or 0
    monster_count = data.get('monsterSheets') or 0
    if not isinstance(human_count, int) or human_count < 0 or not isinstance(monster_count, int) or monster_count < 0:
        raise ValueError('조선·바람의나라 캐릭터 원본 목록 형식을 읽을 수 없습니다')
    rows = [dict(id=f'oprn-charset-joseon{n}',
                 name=f'JoseonBaram{n} · 조선·바람의나라 인물 · OPRN',
                 path=f'assets/generated/charsets/JoseonBaram{n}.png',
                 textureKey=f'tex_oprn_charset_joseon{n}', group='JoseonBaram')
            for n in range(1, human_count + 1)]
    rows.extend(dict(id=f'oprn-charset-baram-monsters{n}',
                     name=f'BaramMonsters{n} · 바람의나라·조선 몬스터 · OPRN',
                     path=f'assets/generated/charsets/BaramMonsters{n}.png',
                     textureKey=f'tex_oprn_charset_baram_monsters{n}', group='BaramMonsters')
                for n in range(1, monster_count + 1))
    return rows


def fallen_mirror_catalog(directory):
    """Fallen Star tower lens-mirror object chip (fallenMirrorCharsets.ts): one literal entry, read field by field."""
    source = (directory / 'fallenMirrorCharsets.ts').read_text()
    block = source.split('export const FALLEN_MIRROR_CHARSET_ASSETS = [', 1)
    texture = re.search(r'export const FALLEN_MIRROR_TEXTURE = "([^"]+)";', source)
    if len(block) != 2 or not texture:
        raise ValueError('폴른 스타 렌즈 거울 칩 원본 목록을 찾을 수 없습니다')
    body = block[1].split('] as const', 1)[0]
    entry = dict(re.findall(r'(\w+):\s*"([^"]*)"', body))
    entry['textureKey'] = texture[1] if re.search(r'textureKey:\s*FALLEN_MIRROR_TEXTURE\b', body) else entry.get('textureKey')
    if body.count('category:') != 1 or not all(entry.get(k) for k in ('id', 'name', 'path', 'textureKey', 'group')):
        raise ValueError('폴른 스타 렌즈 거울 칩 원본 목록 형식을 읽을 수 없습니다')
    return [{k: entry[k] for k in ('id', 'name', 'path', 'textureKey', 'group')}]


def actor_poses_catalog(directory):
    """Baked char-gen-v2 Actor1 pose sheets (actorPosesCharsets.ts): daily/minigame + optional expansion sheets."""
    source = (directory / 'actorPosesCharsets.ts').read_text()
    block = source.split('const ACTOR1_POSE_PROFILES', 1)
    if len(block) != 2:
        raise ValueError('Actor 포즈 캐릭터 원본 목록을 찾을 수 없습니다')
    body = block[1].split('];', 1)[0]
    group = re.search(r'group:\s*"([^"]+)"', source)
    if not group:
        raise ValueError('Actor 포즈 캐릭터 그룹을 찾을 수 없습니다')
    kind_labels = {
        'dailySheetNum': '포즈 8종 (수면·앉기·감정·부상·액션)',
        'minigameSheetNum': '미니게임·생활 8종 (낚시·채광·농사·요리·퍼즐·춤)',
        'combatSheetNum': '액션전투 8종 (전력질주·구르기·검베기·창찌르기·활·방패·기모으기·쓰러짐)',
        'exploreSheetNum': '탐험·잠입 8종 (점프·살금걸음·당기기·횃불·아이템획득·엿보기·미끄러짐·상태이상)',
        'dramaSheetNum': '드라마·감정 8종 (웃음울음·분노삐짐·건배식사·경례손인사·대화·연애선물·연구·졸음)',
    }
    numbered = []
    for entry_body in re.findall(r'\{[^{}]*actorIndex:\s*\d+[^{}]*\}', body, flags=re.DOTALL):
        short_match = re.search(r'shortName:\s*"([^"]+)"', entry_body)
        if not short_match:
            continue
        short_name = short_match[1]
        for field, kind_label in kind_labels.items():
            num_match = re.search(rf'{field}:\s*(\d+)', entry_body)
            if not num_match:
                continue
            number = int(num_match[1])
            numbered.append((number, dict(
                id=f'oprn-charset-actor-poses{number}',
                name=f'ActorPoses{number} · {short_name} {kind_label} · OPRN',
                path=f'assets/generated/charsets/ActorPoses{number}.png',
                textureKey=f'tex_oprn_charset_actor_poses{number}',
                group=group[1],
            )))
    if not numbered:
        raise ValueError('Actor 포즈 캐릭터 원본 목록 형식을 읽을 수 없습니다')
    numbered.sort(key=lambda pair: pair[0])
    return [row for _, row in numbered]


def astra_master_catalog(directory):
    """Baked char-gen-v3 Astra 6.3 Medium master sheets (astraMasterCharsets.ts + astraMasterCharsets.json)."""
    data = json.loads((directory / 'astraMasterCharsets.json').read_text())
    series = data.get('series')
    if not isinstance(series, list) or not series:
        raise ValueError('Astra 마스터 캐릭터 원본 목록 형식을 읽을 수 없습니다')
    rows = []
    for s in series:
        prefix, slug, group, count = s.get('prefix'), s.get('slug'), s.get('group'), s.get('sheets')
        if not all(isinstance(v, str) and v for v in (prefix, slug, group)) or not isinstance(count, int) or count < 1:
            raise ValueError('Astra 마스터 캐릭터 시리즈 형식을 읽을 수 없습니다')
        for n in range(1, count + 1):
            rows.append(dict(
                id=f'oprn-charset-{slug}{n}',
                name=f'{prefix}{n} · {group} · OPRN',
                path=f'assets/generated/charsets/astra/{prefix}{n}.png',
                textureKey=f'tex_oprn_charset_{slug}{n}',
                group=group,
            ))
    return rows


def harness_monster_charsets(directory):
    """Walking chips baked from the species-harness bundle. Sheet count lives in the manifest."""
    count = json.loads((directory / 'harnessMonsterBundle.json').read_text()).get('fieldSheets') or 0
    if not isinstance(count, int) or count < 0:
        raise ValueError('몬스터 수집 따라다니기 칩 목록 형식을 읽을 수 없습니다')
    return [dict(id=f'oprn-charset-harness-monster{n}',
                 name=f'HarnessMonster{n} · 몬스터 수집 따라다니기 칩 · OPRN',
                 path=f'assets/harnesses/monster-collect-species/field/chips-{n}.png',
                 textureKey=f'tex_oprn_charset_harness_monster{n}', group='Monster')
            for n in range(1, count + 1)]


def editor_catalog():
    """Read registered literal assets; fail closed if a new catalog provider appears."""
    directory = H.ROOT / 'src/assets'
    providers = re.findall(r'\.\.\.([A-Z_]+)', (directory / 'charsetCatalog.ts').read_text().split('export const CHARSET_ASSETS:')[1].split('];')[0])
    expected = {'EASYRPG_CHARSET_ASSETS', 'SCARLOXY_CHARSET_ASSETS',
                'FARMING_ANIMAL_CHARSET_ASSETS', 'OPRN_MONSTER_CHARSET_ASSETS',
                'UNDEAD_CHARSET_ASSETS',
                'HARNESS_MONSTER_CHARSET_ASSETS', 'WIZARDING_CHARSET_ASSETS', 'JOSEON_CHARSET_ASSETS', 'HEROES_CHARSET_ASSETS', 'FANTASY_PEOPLE_CHARSET_ASSETS', 'MODERN_CHARSET_ASSETS',
                'MODERN_SCHOOL_CHARSET_ASSETS', 'MODERN_CITY_CHARSET_ASSETS', 'FANTASY_CROWD_CHARSET_ASSETS', 'FANTASY_REALMS_CHARSET_ASSETS', 'THEME_CROWD_CHARSET_ASSETS',
                'SCARLOXY_PEOPLE_CHARSET_ASSETS', 'FALLEN_MIRROR_CHARSET_ASSETS', 'ACTOR_POSES_CHARSET_ASSETS', 'ASTRA_MASTER_CHARSET_ASSETS'}
    if set(providers) != expected:
        raise ValueError('에디터 캐릭터 카탈로그 공급자가 바뀌었습니다. 원본 목록 연결을 갱신하세요.')
    result = []
    for filename, constant in (('easyrpgRtp.ts', 'EASYRPG_CHARSET_ASSETS'),
                               ('scarloxyPack.ts', 'SCARLOXY_CHARSET_ASSETS'),
                               ('farmingSprites.ts', 'FARMING_ANIMAL_CHARSET_ASSETS')):
        text = (directory / filename).read_text()
        prefix = re.search(r'const ASSET_DIR = "([^"]+)"', text)
        text = text.split('export const ' + constant + ' = [', 1)[1].split('] as ', 1)[0]
        for block in re.findall(r'\{\s*category:\s*"charset".*?\}\s*(?=,|\n)', text, re.S):
            entry = dict(re.findall(r'(\w+):\s*"([^"]*)"', block))
            path = re.search(r'\bpath:\s*`\$\{ASSET_DIR\}([^`]+)`', block)
            if path and prefix:
                entry['path'] = prefix[1] + path[1]
            if not all(entry.get(k) for k in ('id', 'path', 'textureKey', 'group')):
                raise ValueError('캐릭터 원본 목록 형식을 읽을 수 없습니다: ' + filename)
            result.append(entry)
    text = (directory / 'oprnMonsterCharsets.ts').read_text()
    for number, label in re.findall(r'\{ n: (\d+), name: "([^"]+)" \}', text):
        result.append(dict(id=f'easyrpg-charset-monster{number}', name=label,
                           path=f'assets/generated/charsets/Monster{number}.png',
                           textureKey=f'tex_easyrpg_charset_monster{number}', group='Monster'))
    result.extend(harness_monster_charsets(directory))
    result.extend(wizarding_catalog(directory))
    result.extend(joseon_catalog(directory))
    result.extend(heroes_catalog(directory))
    result.extend(fantasy_people_catalog(directory))
    result.extend(modern_catalog(directory))
    result.extend(modern_school_catalog(directory))
    result.extend(modern_city_catalog(directory))
    result.extend(fantasy_crowd_catalog(directory))
    result.extend(fantasy_realms_catalog(directory))
    result.extend(theme_crowd_catalog(directory))
    result.extend(scarloxy_people_catalog(directory))
    result.extend(undead_catalog(directory))
    result.extend(fallen_mirror_catalog(directory))
    result.extend(actor_poses_catalog(directory))
    result.extend(astra_master_catalog(directory))
    if len({r['id'] for r in result}) != len(result):
        raise ValueError('에디터 원본 ID가 중복됐습니다')
    return result


def normalize(image):
    """Keep native opaque RGB exactly; flatten only transparent pixels to the engine key."""
    rgba = image.convert('RGBA')
    alpha = rgba.getpixel((0, 0))[3] < 128
    key = rgba.getpixel((0, 0))[:3]
    pixels = list(rgba.getdata())
    if any(p[:3] == C.KEY and (p[3] >= 128 if alpha else p[:3] != key) for p in pixels):
        raise ValueError('원본 몸체가 에디터 투명 색 키를 사용합니다')
    flat = Image.new('RGB', image.size)
    flat.putdata([p[:3] if (p[3] >= 128 if alpha else p[:3] != key) else C.KEY for p in pixels])
    return flat


def interleave(sheets, count):
    """Visit every sheet before another slot from the same sheet; retain all unique seeds."""
    ordered = []
    groups = ('Monster', 'Actor', 'People', 'Scarloxy', 'Farm', 'Template')
    buckets = {g: [s for s in sheets if s['group'] == g] for g in groups}
    while any(buckets.values()):
        for group in groups:
            if buckets[group]:
                ordered.append(buckets[group].pop(0))
    pool = []
    for index in range(max((len(s['seeds']) for s in ordered), default=0)):
        for sheet in ordered:
            if index < len(sheet['seeds']):
                pool.append(sheet['seeds'][index])
    if not pool:
        raise ValueError('사용할 수 있는 에디터 걷기 원본이 없습니다')
    return [pool[i % len(pool)] for i in range(max(count, len(pool)))]


def create(name='에디터 전체 캐릭터 원본'):
    rid = datetime.now().strftime('%Y%m%d-%H%M%S') + '-catalog-' + uuid.uuid4().hex[:8]
    root = H.DATA / 'recipes' / rid
    root.mkdir(parents=True)
    source_dir = H.ROOT / 'src/assets'
    mappings = json.loads((source_dir / 'sharedCharacterGraphics.json').read_text())['mappings']
    labels = {(m['textureKey'], m['characterIndex']): m for m in mappings}
    sheets, skipped, files = [], [], {}
    try:
        for entry in editor_catalog():
            if entry['group'] == 'Wizarding':
                skipped.append(dict(assetId=entry['id'], reason='마법 학교 시트는 카탈로그에 연결돼 있고, 봉인된 20시트 걷기 원본에는 넣지 않는다'))
                continue
            if entry['group'] == 'Modern':
                skipped.append(dict(assetId=entry['id'], reason='현대 연애 인물 칩은 이 공방의 산출물이다. 카탈로그에 연결돼 있고, 봉인된 20시트 걷기 원본에는 넣지 않는다'))
                continue
            if entry['group'] == 'RefmapDoll':
                skipped.append(dict(assetId=entry['id'], reason='REFMAP 변형 인물 칩은 char-gen 산출물(제3자 소재 변형)이다. 카탈로그에 연결돼 있고, 봉인된 20시트 걷기 원본에는 넣지 않는다'))
                continue
            if entry['group'] == 'ScarloxyPeople':
                skipped.append(dict(assetId=entry['id'], reason='Scarloxy 변형 인물 칩은 이 공방의 산출물이다. 카탈로그에 연결돼 있고, 봉인된 20시트 걷기 원본에는 넣지 않는다'))
                continue
            if entry['group'] == 'Heroes':
                skipped.append(dict(assetId=entry['id'], reason='직업 인물 칩(pick-6 채택)은 이 공방의 산출물이다. 카탈로그에 연결돼 있고, 봉인된 20시트 걷기 원본에는 넣지 않는다'))
                continue
            if entry['group'] == 'FantasyPeople':
                skipped.append(dict(assetId=entry['id'], reason='판타지 직업·마을 인물 칩(easyrpg-charset-batch 채택)은 산출물이다. 카탈로그에 연결돼 있고, 봉인된 20시트 걷기 원본에는 넣지 않는다'))
                continue
            if entry['group'] == 'Undead':
                skipped.append(dict(assetId=entry['id'], reason='좀비·언데드 칩(char-gen-v2 채택)은 산출물이다. 카탈로그에 연결돼 있고, 봉인된 20시트 걷기 원본에는 넣지 않는다'))
                continue
            if entry['id'].startswith('oprn-charset-harness-monster'):
                skipped.append(dict(assetId=entry['id'], reason='몬스터 수집 따라다니기 칩은 카탈로그에 연결돼 있고, 봉인된 20시트 걷기 원본에는 넣지 않는다'))
                continue
            if entry['id'] in ('easyrpg-charset-monster7', 'easyrpg-charset-monster8', 'easyrpg-charset-monster9', 'easyrpg-charset-monster10', 'easyrpg-charset-monster11', 'easyrpg-charset-monster12'):
                skipped.append(dict(assetId=entry['id'], reason='절지류·수생·마도병기·장르 확장 몬스터 칩(Monster7~12)은 카탈로그에 연결돼 있고, 봉인된 20시트 걷기 원본에는 넣지 않는다'))
                continue
            if entry['group'] not in WALKING_GROUPS or entry['group'] == 'Animal':
                skipped.append(dict(assetId=entry['id'], reason='Animal은 고정한 동물 영역의 별도 실행으로 제작' if entry['group'] == 'Animal' else '문·기물·탈것은 걷는 캐릭터 원본이 아님'))
                continue
            path = (H.ROOT / 'public' / entry['path']).resolve(strict=True)
            if not path.is_relative_to((H.ROOT / 'public/assets').resolve()):
                raise ValueError('원본이 에디터 자산 경로 밖에 있습니다')
            image = Image.open(path)
            if image.size != (288, 256):
                raise ValueError(f'지원하지 않는 원본 크기: {entry["id"]} {image.size}')
            flat = normalize(image)
            iid = 'catalog-' + hashlib.sha256(flat.tobytes()).hexdigest()[:20]
            H.INPUTS.mkdir(parents=True, exist_ok=True)
            target = H.INPUTS / (iid + '.png')
            if target.exists():
                if Image.open(target).convert('RGB').tobytes() != flat.tobytes():
                    raise ValueError('저장된 원본 입력 해시가 다릅니다')
            else:
                flat.save(target)
            attribution = (H.ROOT / 'public/assets/ATTRIBUTION.md').read_text()
            metadata = dict(name=entry['name'], src=str(path), catalogReference=entry,
                            originalSha256=R.sha(path), normalization='native RGB; alpha >= 128 if top-left transparent, otherwise top-left RGB key; no resize or palette quantization',
                            licenses=dict(attribution=attribution))
            if entry['path'].startswith('assets/easyrpg/'):
                metadata['licenses'].update({f:(H.RTP / f).read_text() for f in ('AUTHORS.md', 'COPYING')})
            H.write_json_atomic(H.INPUTS / (iid + '.json'), metadata)
            seeds = []
            for slot in range(8):
                try:
                    pal, _, frames = C.from_actor(target, slot)
                    gate = C.gate(pal, frames, (pal, frames), strength='free', check_changed=False)
                    if not gate['ok']:
                        raise ValueError('; '.join(gate['fails']))
                    if all(frames[d, 0] == frames[d, 1] == frames[d, 2] for d in C.DIRS):
                        raise ValueError('이동 프레임이 없는 칸')
                    regions = {d:M._regions(frames[d, 1]) for d in C.DIRS}
                    actual = C.sheet_rgba(pal, frames)
                    block = flat.crop((slot%4*72, slot//4*128, slot%4*72+72, slot//4*128+128))
                    expected = Image.new('RGBA', block.size)
                    expected.putdata([(0, 0, 0, 0) if rgb == C.KEY else (*rgb, 255) for rgb in block.getdata()])
                    # Invisible RGB is immaterial; every alpha and opaque RGB is exact.
                    if list(actual.getdata()) != list(expected.getdata()):
                        raise ValueError('원본 RGBA 재읽기 불일치')
                    base = f'input:{iid}:{slot}'
                    mapping = labels.get((entry['textureKey'], slot), {})
                    kind = 'monster' if entry['group'] == 'Monster' else 'animal' if entry['group'] == 'Farm' or mapping.get('attributes', {}).get('kind') in ('동물', '몬스터') else 'person'
                    label = mapping.get('label', f'{Path(entry["path"]).stem} {slot+1}번')
                    seeds.append(dict(base=base, entry=entry, slot=slot, pal=pal, frames=frames,
                                      label=label, kind=kind, regions=regions))
                except (ValueError, C.GridError) as error:
                    skipped.append(dict(assetId=entry['id'], slot=slot, reason=str(error)))
            if seeds:
                sheets.append(dict(group=entry['group'], seeds=seeds))
        seeds = []
        for index, candidate in enumerate(interleave(sheets, 0)):
            folder = root / 'seeds' / f'{index:03d}'
            folder.mkdir(parents=True)
            pal, frames, entry = candidate['pal'], candidate['frames'], candidate['entry']
            base = candidate['base']
            reference = dict(assetId=entry['id'], textureKey=entry['textureKey'], path=entry['path'],
                             sheet=Path(entry['path']).stem, slot=candidate['slot'],
                             label=candidate['label'], kind=candidate['kind'])
            (folder / 'out.chr.txt').write_text(C.dump(pal, {}, frames, header='에디터 번들 원본 — 사용자 선택 아님'))
            C.sheet_rgba(pal, frames).save(folder / 'source.png')
            shutil.copyfile(H.base_sheet(base)[0], folder / 'input.png')
            shutil.copyfile(H.ROOT / 'public' / entry['path'], folder / 'source-original.png')
            shutil.copyfile(H.HERE / 'catalog-worker.md', folder / 'worker.md')
            H.write_json_atomic(folder / 'source-meta.json', dict(base=base, sourceMode='bundled-editor-reference',
                                generatedByAI=False, catalogReference=reference, regions=candidate['regions']))
            for file in folder.iterdir():
                files[str(file.relative_to(root))] = R.sha(file)
            seeds.append(dict(index=index, sourceId=f'bundled:{entry["id"]}:{candidate["slot"]}', base=base,
                              sourceBase=base, sourceBrief='', authoringMode='grid',
                              folder=str(folder.relative_to(root)), label=candidate['label'],
                              catalogReference=reference, inputSha256=R.sha(folder / 'input.png')))
        for filename in CATALOG_FILES:
            file = root / 'catalog' / filename
            file.parent.mkdir(exist_ok=True)
            shutil.copyfile(source_dir / filename, file)
            files[str(file.relative_to(root))] = R.sha(file)
        for original in (H.ROOT / 'public/assets/ATTRIBUTION.md', H.RTP / 'AUTHORS.md', H.RTP / 'COPYING'):
            file = root / 'licenses' / original.name
            file.parent.mkdir(exist_ok=True)
            shutil.copyfile(original, file)
            files[str(file.relative_to(root))] = R.sha(file)
        H.write_json_atomic(root / 'source-intake.json', dict(sheets=len(sheets), seeds=len(seeds), skipped=skipped))
        files['source-intake.json'] = R.sha(root / 'source-intake.json')
        recipe = dict(version=R.VERSION, id=rid, name=str(name)[:120], at=H.now(), sourceRun=None,
                      sourceMode='bundled-editor-reference', model={k:H.ENGINES['gpt'][k] for k in ('model', 'effort')},
                      animationMode=H.FRAME_AUTHOR_MODE, motionPolicy=M.VERSION, animalPolicy=None, initialImages=0,
                      seeds=seeds, files=files, tools={f:R.sha(H.HERE / f) for f in R.TOOLS + ('catalog_sources.py',)})
        H.write_json_atomic(root / 'recipe.json', recipe)
        H.write_json_atomic(root / 'sealed.json', dict(version=R.VERSION, sha256=R.sha(root / 'recipe.json')))
        R.load(root, check_tools=True)
        return dict(id=rid, sha256=R.sha(root / 'recipe.json'), seeds=len(seeds), sheets=len(sheets))
    except Exception:
        shutil.rmtree(root)
        raise


def enrich_manifest(manifest, recipe):
    for index, row in enumerate(manifest['characters']):
        seed = recipe['seeds'][row['seed']]
        reference = seed['catalogReference']
        row['catalogReference'] = reference
        row['name'] = reference['label'] + ' 변주'
        direction = ('머리와 복식의 형태·배색을 직접 새로 정한다.' if reference['kind'] == 'person'
                     else '원본의 종·체형·이동 방식을 유지하고 얼굴·몸의 재질·문양·작은 형태를 새로 정한다. 슬라임/유령에 사람 다리를 덧붙이지 않는다.')
        row['brief'] = f'{reference["label"]} 계열의 새 캐릭터 {index+1:03d}. 원본의 작은 비율·도트 밀도·네 방향 연결을 기준으로 한다. {direction} 색만 치환하지 말고 12프레임을 직접 저작한다.'
    manifest['catalogSources'] = True
