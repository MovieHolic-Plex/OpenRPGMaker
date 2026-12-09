// project/enemyFieldCharset.ts
// 엔진 공용 몬스터 『필드 보행 외형(4방향 걷기 칩셋)』 정본 해석기 (Phaser 비의존).
// - 현장 커맨드 전투(playSceneFieldCommand)
// - 현장 실시간 액션 / 2D 액션 RPG 스폰(fieldSpawns / playSceneActionCombat)
// - 무대 전투의 심볼 인카운트 및 자료집 미리보기(databaseEnemyFieldChipPreview)
// 위 3곳이 모두 이 단일 정본으로 적의 맵 위 4방향 보행 칩셋을 결정한다.

import { charsetFrameIndex } from "@/assets/easyrpgRtp";
import {
  findGiantBossCharsetAsset,
  GIANT_BOSS_CHARSET_ASSETS,
  GIANT_BOSS_FOOTPRINT,
  GIANT_BOSS_PASS_ROWS,
  giantBossPageGraphic,
  matchGiantBossCharset,
} from "@/assets/giantBossCharsets";
import { standInOriginalArt } from "@/project/defaults/currentMonsterStandIns";
import type { CharacterFootprint, Dir, EnemyRecord, EventPageGraphic, Project } from "@/project/types";

export interface NativeEnemyFieldCell {
  readonly textureKey: string;
  readonly characterIndex: number;
  readonly label: string;
  readonly giant3x3?: boolean;
  readonly baseTint?: number;
}

export const NATIVE_ENEMY_FIELD_CELL_BY_SLUG: Readonly<Record<string, NativeEnemyFieldCell>> = {
  // 슬라임·점액 (Monster1#0)
  "slime-green": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "초록 슬라임" },
  "slime-01": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "슬라임" },
  "slime-blue": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "푸른 슬라임", baseTint: 0x7dd3fc },
  "slime-red": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "붉은 슬라임", baseTint: 0xfca5a5 },
  "slime-metal": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "금속 슬라임", baseTint: 0xe2e8f0 },
  "slime-king": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "슬라임 왕", baseTint: 0xfde047 },
  "king-slime-01": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "슬라임 왕", baseTint: 0xfde047 },
  "slime-cube": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "젤리 큐브", baseTint: 0x67e8f9 },
  "ooze-black": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "검은 점액", baseTint: 0xa78bfa },
  "ooze-acid": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "산성 점액", baseTint: 0xbef264 },

  // 절지·독충 (Monster7#0~7)
  "bat-cave": { textureKey: "tex_easyrpg_charset_monster7", characterIndex: 0, label: "동굴 박쥐" },
  "bat-01": { textureKey: "tex_easyrpg_charset_monster7", characterIndex: 0, label: "동굴 박쥐" },
  "bat-vampire": { textureKey: "tex_easyrpg_charset_monster7", characterIndex: 0, label: "흡혈 박쥐", baseTint: 0xfca5a5 },
  "bee-giant": { textureKey: "tex_easyrpg_charset_monster7", characterIndex: 1, label: "거대 말벌" },
  "spider-cave": { textureKey: "tex_easyrpg_charset_monster7", characterIndex: 2, label: "동굴 거미" },
  "spider-widow": { textureKey: "tex_easyrpg_charset_monster7", characterIndex: 2, label: "과부 거미", baseTint: 0xd8b4fe },
  "scorpion-sand": { textureKey: "tex_easyrpg_charset_monster7", characterIndex: 3, label: "모래 전갈" },
  "beetle-horn": { textureKey: "tex_easyrpg_charset_monster7", characterIndex: 4, label: "뿔 딱정벌레" },
  "mantis-blade": { textureKey: "tex_easyrpg_charset_monster7", characterIndex: 5, label: "칼날 사마귀" },
  "centipede-fire": { textureKey: "tex_easyrpg_charset_monster7", characterIndex: 6, label: "화염 지네" },
  "ant-soldier": { textureKey: "tex_easyrpg_charset_monster7", characterIndex: 7, label: "병정 개미" },

  // 수생·야수·마검·마안 (Monster8#0~7)
  "rat-giant": { textureKey: "tex_easyrpg_charset_monster8", characterIndex: 0, label: "거대 시궁쥐" },
  "crab-rock": { textureKey: "tex_easyrpg_charset_monster8", characterIndex: 1, label: "바위 대게" },
  "shark-land": { textureKey: "tex_easyrpg_charset_monster8", characterIndex: 2, label: "육상 상어" },
  "fish-piranha": { textureKey: "tex_easyrpg_charset_monster8", characterIndex: 2, label: "피라냐", baseTint: 0x86efac },
  "squid-deep": { textureKey: "tex_easyrpg_charset_monster8", characterIndex: 3, label: "심해 오징어" },
  "eel-electric": { textureKey: "tex_easyrpg_charset_monster8", characterIndex: 4, label: "전기 뱀장어" },
  "sword-flying": { textureKey: "tex_easyrpg_charset_monster8", characterIndex: 5, label: "부유하는 마검" },
  "worm-sand": { textureKey: "tex_easyrpg_charset_monster8", characterIndex: 6, label: "모래 지렁이" },
  "eye-floating": { textureKey: "tex_easyrpg_charset_monster8", characterIndex: 7, label: "부유하는 눈" },

  // 언데드 (Undead2 QA + Monster1 + UndeadBoss1 3×3)
  "skeleton-archer": { textureKey: "tex_oprn_charset_undead2", characterIndex: 3, label: "해골 숲 사수" },
  "mine-skel-archer": { textureKey: "tex_oprn_charset_undead2", characterIndex: 3, label: "해골 숲 사수" },
  "skeleton-bone": { textureKey: "tex_oprn_charset_undead2", characterIndex: 2, label: "해골 보병 전사" },
  "skeleton-01": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 4, label: "해골" },
  "bonepile-crawler": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 4, label: "해골" },
  "skeleton-knight": { textureKey: "tex_oprn_charset_undead2", characterIndex: 1, label: "타락한 망자 기사" },
  "knight-fallen": { textureKey: "tex_oprn_charset_undead2", characterIndex: 1, label: "타락한 망자 기사" },
  "zombie-rot": { textureKey: "tex_oprn_charset_undead2", characterIndex: 0, label: "역병 좀비" },
  "zombie-01": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 5, label: "좀비" },
  "ghoul-grave": { textureKey: "tex_oprn_charset_undead1", characterIndex: 7, label: "구울" },
  "ghoul-01": { textureKey: "tex_oprn_charset_undead1", characterIndex: 7, label: "구울" },
  "mummy-bandage": { textureKey: "tex_oprn_charset_undead2", characterIndex: 4, label: "고대 미라" },
  "banshee-wail": { textureKey: "tex_oprn_charset_undead2", characterIndex: 6, label: "밴시 망령" },
  "wraith-dark": { textureKey: "tex_oprn_charset_undead2", characterIndex: 6, label: "밴시 망령" },
  "revenant-vengeful": { textureKey: "tex_oprn_charset_undead2", characterIndex: 1, label: "망자 기사" },
  "ghost-pale": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 3, label: "유령" },
  "ghost-01": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 3, label: "유령" },
  "specter-01": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 3, label: "유령" },
  "lich-frost": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 6, label: "스켈레톤 메이지" },

  // 골렘·구조물
  "golem-stone": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 4, label: "스톤 골렘" },
  "golem-01": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 4, label: "스톤 골렘" },
  "golem-iron": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 4, label: "철 골렘", baseTint: 0xcbd5e1 },
  "golem-crystal": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 4, label: "수정 골렘", baseTint: 0x67e8f9 },
  "golem-clay": { textureKey: "tex_easyrpg_charset_monster4", characterIndex: 5, label: "이끼 골렘" },
  "gargoyle-stone": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 4, label: "스톤 골렘" },
  "mimic-chest": { textureKey: "tex_easyrpg_charset_monster5", characterIndex: 0, label: "미믹" },
  "armor-living": { textureKey: "tex_easyrpg_charset_monster5", characterIndex: 1, label: "저주 갑옷" },
  "sword-cursed": { textureKey: "tex_easyrpg_charset_monster8", characterIndex: 5, label: "부유하는 마검" },
  "puppet-string": { textureKey: "tex_easyrpg_charset_monster5", characterIndex: 3, label: "저주 인형" },
  "totem-cursed": { textureKey: "tex_easyrpg_charset_monster5", characterIndex: 4, label: "마도서 괴물" },
  "scarecrow-field": { textureKey: "tex_easyrpg_charset_monster5", characterIndex: 5, label: "허수아비 괴물" },

  // 드래곤·마족·보스
  "dragon": { textureKey: "tex_easyrpg_charset_monster3", characterIndex: 5, label: "붉은 드래곤" },
  "dragon-red": { textureKey: "tex_easyrpg_charset_monster3", characterIndex: 5, label: "붉은 드래곤" },
  "dragon-01": { textureKey: "tex_easyrpg_charset_monster3", characterIndex: 5, label: "붉은 드래곤" },
  "dragon-blue": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 1, label: "청룡" },
  "dragon-whelp": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 5, label: "드레이크" },
  "wyvern-cliff": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 5, label: "드레이크" },
  "hydra-three": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 5, label: "드레이크" },
  "hydra-swamp": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 5, label: "드레이크", baseTint: 0x86efac },
  "dragon-bone": { textureKey: "tex_oprn_boss_charset_undead1", characterIndex: 1, label: "고대 해골 드래곤", giant3x3: true },
  "behemoth-horn": { textureKey: "tex_oprn_boss_charset_undead1", characterIndex: 2, label: "거대 시체 괴수", giant3x3: true },
  "demon-lord": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 7, label: "마왕" },
  "imp-mischief": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 1, label: "붉은 악마" },
  "angel-fallen": { textureKey: "tex_easyrpg_charset_monster6", characterIndex: 7, label: "타락 천사" },

  // 아인·식물·정령·야수·조류
  "orc-warrior": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 2, label: "오크" },
  "orc-01": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 2, label: "오크" },
  "orc-shaman": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 2, label: "오크 주술사", baseTint: 0xc084fc },
  "goblin-scout": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 2, label: "고블린" },
  "goblin-brute": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 2, label: "고블린 폭력배", baseTint: 0xfdba74 },
  "kobold-digger": { textureKey: "tex_easyrpg_charset_monster4", characterIndex: 4, label: "둔갑사" },
  "troll-cave": { textureKey: "tex_easyrpg_charset_monster6", characterIndex: 2, label: "사이클롭스" },
  "ogre-club": { textureKey: "tex_easyrpg_charset_monster6", characterIndex: 2, label: "사이클롭스" },
  "minotaur-maze": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 7, label: "미노타우르스" },
  "centaur-plains": { textureKey: "tex_easyrpg_charset_monster3", characterIndex: 3, label: "기마 괴물" },
  "harpy-cliff": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 0, label: "하피" },
  "harpy-01": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 0, label: "하피" },
  "lizardman-spear": { textureKey: "tex_easyrpg_charset_monster6", characterIndex: 4, label: "바실리스크" },
  "snake-viper": { textureKey: "tex_easyrpg_charset_monster6", characterIndex: 4, label: "바실리스크" },
  "salamander-flame": { textureKey: "tex_easyrpg_charset_monster6", characterIndex: 4, label: "바실리스크", baseTint: 0xfca5a5 },
  "cockatrice-beak": { textureKey: "tex_easyrpg_charset_monster6", characterIndex: 6, label: "키메라" },
  "griffin-sky": { textureKey: "tex_easyrpg_charset_monster6", characterIndex: 6, label: "키메라" },
  "moth-dust": { textureKey: "tex_easyrpg_charset_monster6", characterIndex: 3, label: "나방 인간" },
  "kappa-01": { textureKey: "tex_easyrpg_charset_monster4", characterIndex: 2, label: "갓파" },
  "treant-ancient": { textureKey: "tex_easyrpg_charset_monster4", characterIndex: 0, label: "트렌트" },
  "plant-carnivore": { textureKey: "tex_easyrpg_charset_monster4", characterIndex: 7, label: "만드라고라" },
  "mushroom-spore": { textureKey: "tex_easyrpg_charset_monster4", characterIndex: 1, label: "버섯 요정" },
  "spirit-fire": { textureKey: "tex_easyrpg_charset_monster5", characterIndex: 7, label: "촛불 임프" },
  "wisp-blue": { textureKey: "tex_easyrpg_charset_monster5", characterIndex: 2, label: "초롱 귀신" },
  "spirit-water": { textureKey: "tex_easyrpg_charset_monster4", characterIndex: 6, label: "얼음 요정" },
  "sylph-air": { textureKey: "tex_easyrpg_charset_monster4", characterIndex: 6, label: "얼음 요정" },
  "spirit-light": { textureKey: "tex_easyrpg_charset_monster4", characterIndex: 6, label: "얼음 요정", baseTint: 0xfef08a },
  "undine-sea": { textureKey: "tex_easyrpg_charset_monster6", characterIndex: 1, label: "인어 전사" },
  "spirit-wind": { textureKey: "tex_easyrpg_charset_monster6", characterIndex: 5, label: "지니" },
  "spirit-dark": { textureKey: "tex_easyrpg_charset_monster6", characterIndex: 5, label: "지니", baseTint: 0xc084fc },
  "spirit-earth": { textureKey: "tex_easyrpg_charset_monster4", characterIndex: 5, label: "이끼 골렘" },
  "bird-hawk": { textureKey: "tex_oprn_charset_dawning_skybirds", characterIndex: 0, label: "매" },
  "roc-giant": { textureKey: "tex_oprn_charset_dawning_skybirds", characterIndex: 2, label: "거대 괴조" },
  "phoenix-rebirth": { textureKey: "tex_oprn_charset_dawning_skybirds", characterIndex: 1, label: "불사조", baseTint: 0xfdba74 },
  "tiger-saber": { textureKey: "tex_easyrpg_charset_animal", characterIndex: 6, label: "호랑이" },
  "wolf-grey": { textureKey: "tex_easyrpg_charset_animal", characterIndex: 0, label: "들개" },
  "wolf-dire": { textureKey: "tex_easyrpg_charset_animal", characterIndex: 0, label: "다이어 울프", baseTint: 0xcbd5e1 },
  "hound-hell": { textureKey: "tex_easyrpg_charset_animal", characterIndex: 0, label: "지옥 사냥개", baseTint: 0xfca5a5 },
  "cat-01": { textureKey: "tex_easyrpg_charset_animal", characterIndex: 1, label: "들고양이" },
  "cat-shadow": { textureKey: "tex_easyrpg_charset_animal", characterIndex: 1, label: "그림자 고양이", baseTint: 0xc4b5fd },
  "goat-mountain": { textureKey: "tex_easyrpg_charset_animal", characterIndex: 3, label: "산양" },
  "deer-forest": { textureKey: "tex_easyrpg_charset_animal", characterIndex: 3, label: "사슴" },
  "boar-tusk": { textureKey: "tex_easyrpg_charset_animal", characterIndex: 4, label: "멧돼지" },
  "horse-01": { textureKey: "tex_easyrpg_charset_animal", characterIndex: 5, label: "야생마" },
  "bear-brown": { textureKey: "tex_easyrpg_charset_animal", characterIndex: 7, label: "맹수" },
  "ape-stone": { textureKey: "tex_easyrpg_charset_monster6", characterIndex: 2, label: "거대 유인원" },
  "unicorn-horn": { textureKey: "tex_easyrpg_charset_animal", characterIndex: 5, label: "유니콘" },
  "bandit-mask": { textureKey: "tex_easyrpg_charset_actor2", characterIndex: 0, label: "산적" },
  "mage-rogue": { textureKey: "tex_easyrpg_charset_monster3", characterIndex: 6, label: "붉은 마도사" },

  // 장르 인간형·기갑 적 (Monster9#0~7)
  "pirate-deckhand": { textureKey: "tex_easyrpg_charset_monster9", characterIndex: 0, label: "해적 선원" },
  "pirate-gunner": { textureKey: "tex_easyrpg_charset_monster9", characterIndex: 1, label: "화승총 해적" },
  "corsair-raider": { textureKey: "tex_easyrpg_charset_monster9", characterIndex: 2, label: "해골 갑판병" },
  "frost-knight": { textureKey: "tex_easyrpg_charset_monster9", characterIndex: 3, label: "빙결 기사" },
  "furnace-trooper": { textureKey: "tex_easyrpg_charset_monster9", characterIndex: 4, label: "용광로 화염병" },
  "bronze-golem": { textureKey: "tex_easyrpg_charset_monster9", characterIndex: 5, label: "청동 기갑병" },
  "cyber-punk": { textureKey: "tex_easyrpg_charset_monster9", characterIndex: 6, label: "사이버 갱" },
  "cyber-enforcer": { textureKey: "tex_easyrpg_charset_monster9", characterIndex: 7, label: "경비 사이보그" },

  // 장르 괴수·드론·보스 (Monster10#0~7)
  "ghost-captain": { textureKey: "tex_easyrpg_charset_monster10", characterIndex: 0, label: "유령 선장" },
  "blizzard-wolf": { textureKey: "tex_easyrpg_charset_monster10", characterIndex: 1, label: "눈보라 늑대" },
  "frost-wraith": { textureKey: "tex_easyrpg_charset_monster10", characterIndex: 2, label: "서리 정령" },
  "winter-archon": { textureKey: "tex_easyrpg_charset_monster10", characterIndex: 3, label: "혹한 대군주" },
  "steam-drone": { textureKey: "tex_easyrpg_charset_monster10", characterIndex: 4, label: "증기 드론" },
  "chronos-colossus": { textureKey: "tex_easyrpg_charset_monster10", characterIndex: 5, label: "태엽 거신" },
  "cyber-drone": { textureKey: "tex_easyrpg_charset_monster10", characterIndex: 6, label: "사이버 드론" },
  "omega-mech": { textureKey: "tex_easyrpg_charset_monster10", characterIndex: 7, label: "오메가 메카" },

  // 사막·폐허·마법 괴수·보스 (Monster11#0~7)
  "scarab-beetle": { textureKey: "tex_easyrpg_charset_monster11", characterIndex: 0, label: "황금 스카라베" },
  "anubis-guard": { textureKey: "tex_easyrpg_charset_monster11", characterIndex: 1, label: "아누비스 수호병" },
  "sun-pharaoh": { textureKey: "tex_easyrpg_charset_monster11", characterIndex: 2, label: "태양 파라오" },
  "rad-scorpion": { textureKey: "tex_easyrpg_charset_monster11", characterIndex: 3, label: "방사능 전갈" },
  "scrap-hound": { textureKey: "tex_easyrpg_charset_monster11", characterIndex: 4, label: "고철 사냥개" },
  "ruin-behemoth": { textureKey: "tex_easyrpg_charset_monster11", characterIndex: 5, label: "폐허 거수" },
  "cursed-grimoire": { textureKey: "tex_easyrpg_charset_monster11", characterIndex: 6, label: "저주받은 마도서" },
  "elder-chimera": { textureKey: "tex_easyrpg_charset_monster11", characterIndex: 7, label: "마도 키메라" },

  // 사막·폐허·마법 인간형 적 (Monster12#0~3)
  "dune-raider": { textureKey: "tex_easyrpg_charset_monster12", characterIndex: 0, label: "사막 약탈자" },
  "rust-marauder": { textureKey: "tex_easyrpg_charset_monster12", characterIndex: 1, label: "폐허 약탈자" },
  "dark-wizard": { textureKey: "tex_easyrpg_charset_monster12", characterIndex: 2, label: "어둠 마법사" },
  "rune-warden": { textureKey: "tex_easyrpg_charset_monster12", characterIndex: 3, label: "룬 갑주병" },
};

/**
 * 적 레코드에서 정규 4방향 필드 보행 칩셋 슬롯을 찾는다.
 * Monster1~8 · Undead1~2 · UndeadBoss1 · FantasyBoss1 · DawningSkybirds · Animal 로
 * 기본 DB 적 전종(100%)이 전용 4방향 보행 칩을 갖는다. 커스텀 업로드 일러스트만 파생 보행칩으로 넘긴다.
 */
export function resolveNativeEnemyFieldCell(record: EnemyRecord, isBossContext = false): NativeEnemyFieldCell | undefined {
  const bossMatch = matchGiantBossCharset(`${record.name} ${record.id}`, { bossContext: isBossContext });
  if (bossMatch) {
    return {
      textureKey: bossMatch.asset.textureKey,
      characterIndex: bossMatch.characterIndex,
      label: bossMatch.semantic.label,
      giant3x3: true,
    };
  }

  const trueResourceId = standInOriginalArt(record) ?? record.monsterResourceId;
  const trueSlug = /^generated-enemy-(.+)$/.exec(trueResourceId ?? "")?.[1];
  const idSlug = record.id.replace(/^enemy_(?:v2_(?:boss|midBoss|field)_|path_[^_]+_)?/u, "").replace(/_/gu, "-");
  const candidateSlug = (idSlug && NATIVE_ENEMY_FIELD_CELL_BY_SLUG[idSlug] ? idSlug : undefined)
    ?? (trueSlug && NATIVE_ENEMY_FIELD_CELL_BY_SLUG[trueSlug] ? trueSlug : undefined);
  if (candidateSlug) {
    const found = NATIVE_ENEMY_FIELD_CELL_BY_SLUG[candidateSlug]!;
    const heavyBoss = isBossContext && (Boolean(record.fieldBoss) || record.role === "boss" || (record.stats?.maxHp ?? 0) >= 600);
    if (isBossContext && candidateSlug === "lich-frost") {
      return { textureKey: "tex_oprn_boss_charset_undead1", characterIndex: 0, label: "리치 대군주", giant3x3: true };
    }
    if (heavyBoss && candidateSlug === "skeleton-knight") {
      return { textureKey: "tex_oprn_boss_charset_undead1", characterIndex: 3, label: "심연 사령 기마왕", giant3x3: true };
    }
    if (heavyBoss && (candidateSlug === "dragon-red" || candidateSlug === "dragon" || candidateSlug === "dragon-01")) {
      return { textureKey: "tex_oprn_boss_charset_fantasy1", characterIndex: 0, label: "고대 화염 드래곤", giant3x3: true };
    }
    if (heavyBoss && (candidateSlug === "golem-stone" || candidateSlug === "golem-iron" || candidateSlug === "golem-01")) {
      return { textureKey: "tex_oprn_boss_charset_fantasy1", characterIndex: 1, label: "태고의 룬 거신병", giant3x3: true };
    }
    if (heavyBoss && candidateSlug === "demon-lord") {
      return { textureKey: "tex_oprn_boss_charset_fantasy1", characterIndex: 2, label: "심연의 대마왕", giant3x3: true };
    }
    if (heavyBoss && (candidateSlug === "hydra-three" || candidateSlug === "hydra-swamp")) {
      return { textureKey: "tex_oprn_boss_charset_fantasy1", characterIndex: 3, label: "삼두 마수 히드라", giant3x3: true };
    }
    return found;
  }

  const hay = `${record.id} ${record.name}`.toLowerCase();
  const heavyBoss = isBossContext && (Boolean(record.fieldBoss) || record.role === "boss" || (record.stats?.maxHp ?? 0) >= 600);
  if (/해골\s*(?:궁수|사수)|skeleton[_\s-]*archer/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["skeleton-archer"];
  if (/해골\s*기사|망자\s*기사|데스\s*나이트|skeleton[_\s-]*knight/.test(hay)) {
    return heavyBoss
      ? { textureKey: "tex_oprn_boss_charset_undead1", characterIndex: 3, label: "심연 사령 기마왕", giant3x3: true }
      : NATIVE_ENEMY_FIELD_CELL_BY_SLUG["skeleton-knight"];
  }
  if (/고대\s*해골\s*드래곤|해골\s*(?:드래곤|용)|골룡|bone[_\s-]*dragon/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["dragon-bone"];
  if (/히드라|hydra/.test(hay)) {
    return heavyBoss
      ? { textureKey: "tex_oprn_boss_charset_fantasy1", characterIndex: 3, label: "삼두 마수 히드라", giant3x3: true }
      : NATIVE_ENEMY_FIELD_CELL_BY_SLUG["hydra-three"];
  }
  if (/청룡|푸른\s*드래곤|빙룡|blue[_\s-]*dragon/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["dragon-blue"];
  if (/붉은\s*드래곤|화룡|레드\s*드래곤|dragon/.test(hay)) {
    return heavyBoss
      ? { textureKey: "tex_oprn_boss_charset_fantasy1", characterIndex: 0, label: "고대 화염 드래곤", giant3x3: true }
      : NATIVE_ENEMY_FIELD_CELL_BY_SLUG["dragon-red"];
  }
  if (/드레이크|와이번|비룡|wyvern|drake/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["wyvern-cliff"];
  if (/슬라임\s*왕|킹\s*슬라임/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["slime-king"];
  if (/푸른\s*슬라임/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["slime-blue"];
  if (/붉은\s*슬라임/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["slime-red"];
  if (/금속\s*슬라임|메탈\s*슬라임/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["slime-metal"];
  if (/슬라임|점액|젤리|우즈|slime|ooze/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["slime-green"];
  if (/이끼\s*골렘|점토\s*골렘/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["golem-clay"];
  if (/골렘|거신|석상|기갑|가고일|golem|gargoyle|titan|colossus/.test(hay)) {
    return heavyBoss
      ? { textureKey: "tex_oprn_boss_charset_fantasy1", characterIndex: 1, label: "태고의 룬 거신병", giant3x3: true }
      : NATIVE_ENEMY_FIELD_CELL_BY_SLUG["golem-stone"];
  }
  if (/리치|lich/.test(hay)) {
    return isBossContext
      ? { textureKey: "tex_oprn_boss_charset_undead1", characterIndex: 0, label: "리치 대군주", giant3x3: true }
      : NATIVE_ENEMY_FIELD_CELL_BY_SLUG["lich-frost"];
  }
  if (/밴시|망령|사령|banshee|wraith|revenant/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["banshee-wail"];
  if (/유령|고스트|스펙터|ghost|specter/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["ghost-pale"];
  if (/미라|mummy/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["mummy-bandage"];
  if (/강시|jiangshi/.test(hay)) return { textureKey: "tex_oprn_charset_undead2", characterIndex: 5, label: "부적 붙은 강시" };
  if (/좀비|구울|zombie|ghoul/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["zombie-rot"];
  if (/해골|스켈레톤|skeleton/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["skeleton-bone"];
  if (/박쥐|bat/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["bat-cave"];
  if (/말벌|거대\s*벌|벌|hornet|bee|wasp/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["bee-giant"];
  if (/거미|spider/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["spider-cave"];
  if (/전갈|scorpion/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["scorpion-sand"];
  if (/딱정벌레|갑충|beetle/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["beetle-horn"];
  if (/사마귀|mantis/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["mantis-blade"];
  if (/지네|centipede/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["centipede-fire"];
  if (/개미|ant/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["ant-soldier"];
  if (/시궁쥐|거대\s*쥐|쥐|rat/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["rat-giant"];
  if (/대게|바위\s*게|게|crab/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["crab-rock"];
  if (/상어|피라냐|shark|piranha/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["shark-land"];
  if (/오징어|크라켄|squid|kraken/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["squid-deep"];
  if (/뱀장어|eel/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["eel-electric"];
  if (/부유.*검|마검|flying[_\s-]*sword/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["sword-flying"];
  if (/지렁이|샌드웜|worm/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["worm-sand"];
  if (/부유.*눈|마안|비홀더|floating[_\s-]*eye|beholder/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["eye-floating"];
  if (/오크|고블린|orc|goblin/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["orc-warrior"];
  if (/미노타우|minotaur/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["minotaur-maze"];
  if (/미믹|상자|mimic/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["mimic-chest"];
  if (/갑옷|armor/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["armor-living"];
  if (/트렌트|나무|식충|만드라|treant|plant/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["treant-ancient"];
  if (/버섯|mushroom/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["mushroom-spore"];
  if (/늑대|울프|사냥개|wolf|hound/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["wolf-grey"];
  if (/호랑이|검치호|tiger/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["tiger-saber"];
  if (/매|독수리|로크|불사조|새|hawk|bird|phoenix|roc/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["bird-hawk"];
  if (/산적|도적|암살|bandit|rogue|thief/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["bandit-mask"];
  if (/마왕|아크데몬|대악마|demon\s*lord|archdemon/.test(hay)) {
    return heavyBoss
      ? { textureKey: "tex_oprn_boss_charset_fantasy1", characterIndex: 2, label: "심연의 대마왕", giant3x3: true }
      : NATIVE_ENEMY_FIELD_CELL_BY_SLUG["demon-lord"];
  }
  if (/악마|임프|데몬|imp|demon/.test(hay)) return NATIVE_ENEMY_FIELD_CELL_BY_SLUG["imp-mischief"];
  return undefined;
}

/**
 * 필드 스폰(2D 액션 RPG / 심볼 인카운트 공용)을 위한 기본 EventPageGraphic + 거대보스 몸 사각 해석.
 */
export function resolveEnemyFieldEventAppearance(
  project: Project,
  enemy: EnemyRecord | undefined,
  direction: Dir = "down",
): {
  readonly graphic: EventPageGraphic;
  readonly giantFootprint?: CharacterFootprint;
  readonly giantPassRows?: number;
} {
  if (!enemy) return { graphic: { transparent: true } };

  if (enemy.walkChip?.characterResourceId) {
    const rid = enemy.walkChip.characterResourceId;
    const idx = Math.max(0, Math.min(7, enemy.walkChip.characterIndex ?? 0));
    const giant = findGiantBossCharsetAsset(rid) ?? GIANT_BOSS_CHARSET_ASSETS.find((a) => a.textureKey === rid);
    if (giant) {
      return {
        graphic: giantBossPageGraphic(idx, direction, giant.textureKey),
        giantFootprint: GIANT_BOSS_FOOTPRINT,
        giantPassRows: GIANT_BOSS_PASS_ROWS,
      };
    }
    const isUploaded = Boolean(project.assets?.uploaded?.[rid]);
    return {
      graphic: {
        sprite: { type: isUploaded ? "uploaded" : "bundled", id: rid },
        direction,
        pattern: charsetFrameIndex({ characterIndex: idx, direction, pattern: 1 }),
      },
    };
  }

  const isBoss = Boolean(enemy.fieldBoss) || enemy.role === "boss" || (enemy.stats?.maxHp ?? 0) >= 450;
  const native = resolveNativeEnemyFieldCell(enemy, isBoss);
  if (native) {
    if (native.giant3x3) {
      return {
        graphic: giantBossPageGraphic(native.characterIndex, direction, native.textureKey),
        giantFootprint: GIANT_BOSS_FOOTPRINT,
        giantPassRows: GIANT_BOSS_PASS_ROWS,
      };
    }
    return {
      graphic: {
        sprite: { type: "bundled", id: native.textureKey },
        direction,
        pattern: charsetFrameIndex({ characterIndex: native.characterIndex, direction, pattern: 1 }),
      },
    };
  }

  const resourceId = enemy.monsterResourceId;
  if (resourceId) {
    const isUploaded = Boolean(project.assets?.uploaded?.[resourceId]);
    return {
      graphic: {
        sprite: { type: isUploaded ? "uploaded" : "bundled", id: resourceId },
        direction,
        pattern: 0,
      },
    };
  }
  return { graphic: { transparent: true } };
}
