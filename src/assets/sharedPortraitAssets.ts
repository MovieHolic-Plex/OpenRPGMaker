import { FACE_EXPRESSION_SETS } from "./faceExpressionSets";
import expressionSources from "../../scripts/shared-face-expression-sources.json" with { type: "json" };

/**
 * 공용 표정 세트 76종의 대화용 흉상·전신(2026-10-01, scripts/content/portraits/).
 * 세트마다 2모양 × 16표정(얼굴 16칸과 같은 표정) = 32장. 그림: public/assets/shared/portraits/<세트 줄기>/<모양>-<표정>.png
 *
 * id 는 `${세트 id}-${모양}-${표정}` (예: shared-people1-boy-expressions-bust-happy).
 * id 안의 `-bust`/`-full` 이 대화창의 표시 방식을 정한다(dialogue.ts dialoguePortraitMode,
 * facesetPreview.ts faceDisplayModeOf) — 이 규약을 바꾸면 두 곳이 같이 깨진다.
 */
export const SHARED_PORTRAIT_MODES = ["bust", "full"] as const;
export type SharedPortraitMode = (typeof SHARED_PORTRAIT_MODES)[number];
/**
 * 얼굴 16칸과 같은 순서의 표정. base=00, happy=02, surprised=04, angry=09, sad=10 은 대사 표정
 * (DIALOGUE_EMOTION_IDS)과 같은 이름이라 대사 emotion 이 자동으로 고른다. 나머지 11개는 직접 고른다.
 */
export const SHARED_PORTRAIT_EXPRESSIONS = [
  "base", "smile", "happy", "content", "surprised", "embarrassed", "doubtful", "serious",
  "annoyed", "angry", "sad", "crying", "worried", "determined", "shy", "wink",
] as const;
export type SharedPortraitExpression = (typeof SHARED_PORTRAIT_EXPRESSIONS)[number];
/** 대사 emotion 으로 바뀌는 표정(나머지는 내보내기에 자동으로 실리지 않는다 — 직접 참조될 때만). */
export const SHARED_PORTRAIT_DIALOGUE_EXPRESSIONS = ["base", "happy", "sad", "angry", "surprised"] as const satisfies readonly SharedPortraitExpression[];

export type SharedPortraitAsset = {
  readonly id: string;
  readonly name: string;
  /** public/ 아래 경로. 런타임 URL 은 `/${path}`. */
  readonly path: string;
  /** 짝 표정 세트 id(shared-<줄기>-expressions). */
  readonly setId: string;
  readonly mode: SharedPortraitMode;
  readonly expression: SharedPortraitExpression;
  /** 화면 보간. 도트 초상은 pixelated, 현대 연애 고해상도 일러스트는 smooth(보간을 끄면 계단이 생긴다). */
  readonly rendering: "pixel" | "smooth";
};

const MODE_LABELS: Readonly<Record<SharedPortraitMode, string>> = { bust: "흉상", full: "전신" };
export const SHARED_PORTRAIT_EXPRESSION_LABELS: Readonly<Record<SharedPortraitExpression, string>> = {
  base: "기본", smile: "눈웃음", happy: "기쁨", content: "흐뭇함", surprised: "놀람", embarrassed: "당황",
  doubtful: "의심", serious: "진지함", annoyed: "짜증", angry: "분노", sad: "슬픔", crying: "울음",
  worried: "걱정", determined: "결의", shy: "수줍음", wink: "윙크",
};

export function sharedPortraitId(setId: string, mode: SharedPortraitMode, expression: SharedPortraitExpression): string {
  return `${setId}-${mode}-${expression}`;
}

/**
 * 현대 연애 인물 칩(Modern1~3) 24종 짝 초상(2026-10-16 1차 12종 · 2026-10-17 나머지 12종, scripts/content/portraits/modern_portraits.py).
 * 현대 칩에는 48px 얼굴이 없다 — 칩이 정답이고 흉상·전신을 새로 그렸다. 줄기는 `modern-<칩 id 뒤쪽>`(칩 id 와 1:1)이고
 * 표정은 기본·기쁨·놀람·슬픔·당황 5개뿐이다(나머지 11표정은 2단계, 없는 표정은 대사가 기본 그림으로 폴백한다).
 * 대응표(sharedCharacterGraphics.json)가 칩 → 이 세트의 흉상 base 를 「얼굴」로 잇는다.
 */
export const MODERN_PORTRAIT_EXPRESSIONS = ["base", "happy", "surprised", "sad", "embarrassed"] as const satisfies readonly SharedPortraitExpression[];
export const MODERN_PORTRAIT_SETS: readonly { readonly stem: string; readonly name: string }[] = [
  { stem: "modern-uni-boy-navy", name: "남학생 · 남색 블레이저" },
  { stem: "modern-uni-boy-sidetail", name: "남학생 · 옆머리 묶음" },
  { stem: "modern-uni-girl-navy", name: "여학생 · 남색 블레이저" },
  { stem: "modern-uni-girl-sailor", name: "여학생 · 세일러복" },
  { stem: "modern-uni-girl-twintail", name: "여학생 · 양갈래" },
  { stem: "modern-casual-boy-hoodie", name: "캐주얼 남 · 회색 후드티" },
  { stem: "modern-casual-girl-mint", name: "캐주얼 여 · 민트 원피스" },
  { stem: "modern-suit-boy-navy", name: "정장 남 · 네이비" },
  { stem: "modern-suit-girl-navy", name: "정장 여 · 남색" },
  { stem: "modern-apron-brown", name: "카페 점원 · 갈색 앞치마" },
  { stem: "modern-teacher-tweed", name: "교수 · 트위드 재킷" },
  { stem: "modern-teacher-cardigan", name: "여선생 · 버건디 카디건" },
  { stem: "modern-uni-boy-grey", name: "남학생 · 회색 블레이저" },
  { stem: "modern-uni-boy-summer", name: "남학생 · 여름 교복" },
  { stem: "modern-uni-girl-bun", name: "여학생 · 올림머리 카디건" },
  { stem: "modern-uni-girl-long", name: "여학생 · 긴 머리 회색 블레이저" },
  { stem: "modern-casual-boy-mustard", name: "캐주얼 남 · 머스터드 스웨트셔츠" },
  { stem: "modern-casual-boy-olive", name: "캐주얼 남 · 올리브 재킷" },
  { stem: "modern-casual-girl-pink", name: "캐주얼 여 · 분홍 후드티" },
  { stem: "modern-casual-girl-lavender", name: "캐주얼 여 · 라벤더 블라우스" },
  { stem: "modern-casual-girl-stripe", name: "캐주얼 여 · 줄무늬 티" },
  { stem: "modern-suit-boy-charcoal", name: "정장 남 · 차콜" },
  { stem: "modern-apron-navy", name: "카페 점원 · 남색 앞치마" },
  { stem: "modern-apron-olive", name: "카페 점원 · 올리브 앞치마" },
  { stem: "modern-konbini-clerk", name: "편의점 점원 · 남색 조끼" },
];

const faceSetPortraits = FACE_EXPRESSION_SETS.flatMap((set) => {
  const folder = set.id.replace(/^shared-/u, "").replace(/-expressions$/u, "");
  return SHARED_PORTRAIT_MODES.flatMap((mode) => SHARED_PORTRAIT_EXPRESSIONS.map((expression) => ({
    id: sharedPortraitId(set.id, mode, expression),
    name: `${set.name} · ${MODE_LABELS[mode]} ${SHARED_PORTRAIT_EXPRESSION_LABELS[expression]}`,
    path: `assets/shared/portraits/${folder}/${mode}-${expression}.png`,
    setId: set.id,
    mode,
    expression,
    rendering: "pixel" as const,
  })));
});
// 옆머리 묶음 남학생 세트는 현대 연애 무대에서 여학생으로 읽혀 같은 교복 남학생 세트로 연결한다.
const MODERN_CLEAN_STEM_OVERRIDES: Readonly<Record<string, string>> = {
  "modern-uni-boy-sidetail": "modern-uni-boy-grey",
};
const modernPortraits = MODERN_PORTRAIT_SETS.flatMap((set) => {
  const setId = `shared-${set.stem}-expressions`;
  return SHARED_PORTRAIT_MODES.flatMap((mode) => MODERN_PORTRAIT_EXPRESSIONS.map((expression) => ({
    id: sharedPortraitId(setId, mode, expression),
    name: `${set.name} · ${MODE_LABELS[mode]} ${SHARED_PORTRAIT_EXPRESSION_LABELS[expression]}`,
    path: `assets/shared/portraits/${MODERN_CLEAN_STEM_OVERRIDES[set.stem] ?? set.stem}/${mode}-${expression}.png`,
    setId,
    mode,
    expression,
    rendering: "smooth" as const,
  })));
});
/**
 * 한 게임의 캐스트를 위해 같은 경로(portraits2 시트 → 정리)로 새로 그린 흉상 세트. 대사 표정 5개·흉상만.
 * 폴른 스타 심문관 발렌(2026-10-25, scripts/content/portraits/fallen_valen.py → cast-portrait 하네스 눈가림 검수 통과).
 */
export const CAST_PORTRAIT_SETS: readonly { readonly stem: string; readonly name: string; readonly hasFull?: boolean }[] = [
  { stem: "fs-inquisitor-valen", name: "심문관 · 푸른 장발 금테" },
  { stem: "sc-blaze-ace", name: "열혈 에이스 카이", hasFull: true },
  { stem: "sc-flora-botanist", name: "약초 원예사 플로라", hasFull: true },
  { stem: "sc-volt-skater", name: "일렉트릭 보더 볼트", hasFull: true },
  { stem: "sc-nurse-serena", name: "몬스터 치유사 세레나", hasFull: true },
  { stem: "sc-bug-leo", name: "곤충채집 소년 레오", hasFull: true },
  { stem: "sc-prof-cedar", name: "몬스터 생태박사 시더", hasFull: true },
  { stem: "sc-frost-kimono", name: "설산 무녀 관장 유키", hasFull: true },
  { stem: "sc-ruin-hiker", name: "고대유적 탐사가 바위", hasFull: true },
  { stem: "sc-pyro-leader", name: "화염 관장 볼케이노", hasFull: true },
  { stem: "sc-aqua-diver", name: "심해 관장 코랄", hasFull: true },
  { stem: "sc-thunder-dj", name: "일렉트로 관장 비트", hasFull: true },
  { stem: "sc-fighting-sensei", name: "격투 사범 강철", hasFull: true },
  { stem: "sc-psychic-oracle", name: "점성술 관장 루나", hasFull: true },
  { stem: "sc-steel-knight", name: "강철 관장 아이언", hasFull: true },
  { stem: "sc-dragon-tamer", name: "드래곤 관장 드레이크", hasFull: true },
  { stem: "sc-fairy-idol", name: "페어리 스타 리본", hasFull: true },
  { stem: "sc-rival-silver", name: "냉혹한 라이벌 실버", hasFull: true },
  { stem: "sc-rival-bianca", name: "명랑 라이벌 벨라", hasFull: true },
  { stem: "sc-nebula-grunt-m", name: "네뷸라단 단원 남", hasFull: true },
  { stem: "sc-nebula-grunt-f", name: "네뷸라단 단원 여", hasFull: true },
  { stem: "sc-nebula-admin", name: "네뷸라단 간부 아레스", hasFull: true },
  { stem: "sc-ranger-red", name: "몬스터 레인저 레온", hasFull: true },
  { stem: "sc-biker-punk", name: "폭주 배틀러 스파크", hasFull: true },
  { stem: "sc-hex-medium", name: "영계 영매사 미즈키", hasFull: true },
  { stem: "sc-mart-clerk", name: "상점 점원 민트", hasFull: true },
  { stem: "sc-breeder-hana", name: "몬스터 브리더 하나", hasFull: true },
  { stem: "sc-chef-pierre", name: "배틀 카페 셰프 피에르", hasFull: true },
  { stem: "sc-sailor-anchovy", name: "항구 선원 마린", hasFull: true },
  { stem: "sc-gentleman-duke", name: "신사 수집가 아서", hasFull: true },
  { stem: "sc-school-kid", name: "트레이너 스쿨 유나", hasFull: true },
  { stem: "sc-archaeo-curator", name: "박물관 학예사 올리비아", hasFull: true },
  { stem: "sc-officer-patrol", name: "마을 순찰경관 제니", hasFull: true },
];
const castPortraits = CAST_PORTRAIT_SETS.flatMap((set) => {
  const setId = `shared-${set.stem}-expressions`;
  const busts = SHARED_PORTRAIT_DIALOGUE_EXPRESSIONS.map((expression) => ({
    id: sharedPortraitId(setId, "bust", expression),
    name: `${set.name} · ${MODE_LABELS.bust} ${SHARED_PORTRAIT_EXPRESSION_LABELS[expression]}`,
    path: `assets/shared/portraits/${set.stem}/bust-${expression}.png`,
    setId,
    mode: "bust" as const,
    expression,
    rendering: "pixel" as const,
  }));
  if (!set.hasFull) return busts;
  return [
    ...busts,
    {
      id: sharedPortraitId(setId, "full", "base"),
      name: `${set.name} · ${MODE_LABELS.full} ${SHARED_PORTRAIT_EXPRESSION_LABELS.base}`,
      path: `assets/shared/portraits/${set.stem}/full-base.png`,
      setId,
      mode: "full" as const,
      expression: "base" as const,
      rendering: "pixel" as const,
    },
  ];
});
/**
 * FantasyPeople 칩셋(oprn-charset-fantasy-people1~)의 짝 흉상·전신 도트 초상(2026-11-29, 72px 흉상·144px 전신·24색 이진 알파).
 * 48×48 짝 얼굴(generated-faceset-missing-fantasy-people1-NN)과 1:1 쌍이며 기본 표정(base) 2종(bust/full)을 제공한다.
 */
export const FANTASY_PEOPLE_PORTRAIT_SETS: readonly {
  readonly stem: string;
  readonly name: string;
  readonly faceId: string;
}[] = [
  { stem: "fp-village-blacksmith", name: "마을 대장장이 장인", faceId: "generated-faceset-missing-fantasy-people1-00" },
  { stem: "fp-academy-mage", name: "마법학회 우등생", faceId: "generated-faceset-missing-fantasy-people1-01" },
  { stem: "fp-woodland-elf-ranger", name: "숲 엘프 궁수", faceId: "generated-faceset-missing-fantasy-people1-02" },
  { stem: "fp-crimson-beret-bard", name: "진홍 베레모 음유시인", faceId: "generated-faceset-missing-fantasy-people1-03" },
  { stem: "fp-sun-paladin-knight", name: "태양성전 여기사", faceId: "generated-faceset-missing-fantasy-people1-04" },
  { stem: "fp-ironfist-monk-master", name: "철권 무도가 사부", faceId: "generated-faceset-missing-fantasy-people1-05" },
  { stem: "fp-starlight-alchemist-kid", name: "별빛 연금술사 소녀", faceId: "generated-faceset-missing-fantasy-people1-06" },
  { stem: "fp-flamebeard-runesmith", name: "화염수염 룬 전사", faceId: "generated-faceset-missing-fantasy-people1-07" },
  { stem: "fp-moonlight-shrine-maiden", name: "달빛 신사 무녀", faceId: "generated-faceset-missing-fantasy-people1-08" },
  { stem: "fp-clockwork-sleuth", name: "태엽 거리 명탐정", faceId: "generated-faceset-missing-fantasy-people1-09" },
  { stem: "fp-forest-herbalist-kid", name: "숲속 약초사 소년", faceId: "generated-faceset-missing-fantasy-people1-10" },
  { stem: "fp-azure-corsair-captain", name: "창해 해적 선장", faceId: "generated-faceset-missing-fantasy-people1-11" },
  { stem: "fp-rose-duelist-fencer", name: "장미 결투 펜서", faceId: "generated-faceset-missing-fantasy-people1-12" },
  { stem: "fp-star-nomad-astrologer", name: "별지기 점성술사", faceId: "generated-faceset-missing-fantasy-people1-13" },
  { stem: "fp-white-priestess-cleric", name: "백은 성녀 클레릭", faceId: "generated-faceset-missing-fantasy-people1-14" },
  { stem: "fp-high-bishop-inquisitor", name: "교황청 대주교", faceId: "generated-faceset-missing-fantasy-people1-15" },
  { stem: "fp-plague-apothecary-doc", name: "역병 의사 약제사", faceId: "generated-faceset-missing-fantasy-people2-00" },
  { stem: "fp-traveling-peddler", name: "등짐 보부상 행상인", faceId: "generated-faceset-missing-fantasy-people2-01" },
  { stem: "fp-guild-receptionist", name: "모험가 길드 접수원", faceId: "generated-faceset-missing-fantasy-people2-02" },
  { stem: "fp-tavern-barmaid", name: "주점 간판 웨이트리스", faceId: "generated-faceset-missing-fantasy-people2-03" },
  { stem: "fp-master-tavern-chef", name: "왕실 주방장 셰프", faceId: "generated-faceset-missing-fantasy-people2-04" },
  { stem: "fp-archsage-elder", name: "백수염 대현자", faceId: "generated-faceset-missing-fantasy-people2-05" },
  { stem: "fp-silver-wolf-samurai", name: "은랑 수인 무사", faceId: "generated-faceset-missing-fantasy-people2-06" },
  { stem: "fp-catfolk-rogue-thief", name: "고양이 수인 의적", faceId: "generated-faceset-missing-fantasy-people2-07" },
  { stem: "fp-dragonkin-crimson-lancer", name: "용인족 진홍 창기사", faceId: "generated-faceset-missing-fantasy-people2-08" },
  { stem: "fp-dark-knight-rival", name: "칠흑 가면 마검사", faceId: "generated-faceset-missing-fantasy-people2-09" },
  { stem: "fp-cult-necromancer", name: "암흑 교단 사령술사", faceId: "generated-faceset-missing-fantasy-people2-10" },
  { stem: "fp-lantern-tunnel-miner", name: "탄광 곡괭이 광부", faceId: "generated-faceset-missing-fantasy-people2-11" },
  { stem: "fp-harbor-old-fisherman", name: "항구 노선원 어부", faceId: "generated-faceset-missing-fantasy-people2-12" },
  { stem: "fp-golden-lion-king", name: "황금 사자 국왕", faceId: "generated-faceset-missing-fantasy-people2-13" },
  { stem: "fp-sapphire-high-queen", name: "사파이어 왕비", faceId: "generated-faceset-missing-fantasy-people2-14" },
  { stem: "fp-azure-crown-prince", name: "푸른 왕세자", faceId: "generated-faceset-missing-fantasy-people2-15" },
  { stem: "fp-rose-emerald-princess", name: "장미 에메랄드 왕녀", faceId: "generated-faceset-missing-fantasy-people3-00" },
  { stem: "fp-royal-guard-captain", name: "왕국 근위대장", faceId: "generated-faceset-missing-fantasy-people3-01" },
  { stem: "fp-grand-chancellor-vizier", name: "왕국 재상", faceId: "generated-faceset-missing-fantasy-people3-02" },
  { stem: "fp-town-halberd-sentry", name: "성문 경비병", faceId: "generated-faceset-missing-fantasy-people3-03" },
  { stem: "fp-silver-manor-butler", name: "은발 저택 노집사", faceId: "generated-faceset-missing-fantasy-people3-04" },
  { stem: "fp-crimson-pyromancer", name: "홍련 화염 마도사", faceId: "generated-faceset-missing-fantasy-people3-05" },
  { stem: "fp-frost-crystal-sorceress", name: "빙결 수정 마녀", faceId: "generated-faceset-missing-fantasy-people3-06" },
  { stem: "fp-storm-thunder-caller", name: "뇌전 마도 술사", faceId: "generated-faceset-missing-fantasy-people3-07" },
  { stem: "fp-emerald-horn-summoner", name: "전통 뿔 소환사 소녀", faceId: "generated-faceset-missing-fantasy-people3-08" },
  { stem: "fp-arcane-librarian-scholar", name: "마법 도서관 사서", faceId: "generated-faceset-missing-fantasy-people3-09" },
  { stem: "fp-celestial-alchemist", name: "성좌 연금술사", faceId: "generated-faceset-missing-fantasy-people3-10" },
  { stem: "fp-shadow-assassin-blade", name: "그림자 암살 자객", faceId: "generated-faceset-missing-fantasy-people3-11" },
  { stem: "fp-scarlet-dice-gambler", name: "방랑 카드 도박사", faceId: "generated-faceset-missing-fantasy-people3-12" },
  { stem: "fp-desert-bounty-hunter", name: "황야 현상금 사냥꾼", faceId: "generated-faceset-missing-fantasy-people3-13" },
  { stem: "fp-harlequin-court-jester", name: "할리퀸 궁정 광대", faceId: "generated-faceset-missing-fantasy-people3-14" },
  { stem: "fp-village-mayor-elder", name: "인자한 마을 촌장", faceId: "generated-faceset-missing-fantasy-people3-15" },
  { stem: "fp-sunflower-bakery-girl", name: "해바라기 빵집 소녀", faceId: "generated-faceset-missing-fantasy-people4-00" },
  { stem: "fp-griffin-order-templar", name: "그리핀 기사단 성전사", faceId: "generated-faceset-missing-fantasy-people4-01" },
  { stem: "fp-abbey-novice-nun", name: "수도원 수련 수녀", faceId: "generated-faceset-missing-fantasy-people4-02" },
  { stem: "fp-wandering-zen-pilgrim", name: "순례 수도승", faceId: "generated-faceset-missing-fantasy-people4-03" },
  { stem: "fp-cathedral-bell-acolyte", name: "대성당 종지기 소년", faceId: "generated-faceset-missing-fantasy-people4-04" },
  { stem: "fp-imperial-navy-admiral", name: "제국 해군 제독", faceId: "generated-faceset-missing-fantasy-people4-05" },
  { stem: "fp-coral-pearl-diver", name: "산호 진주 잠수사", faceId: "generated-faceset-missing-fantasy-people4-06" },
  { stem: "fp-dockyard-shipwright", name: "조선소 선박 목수", faceId: "generated-faceset-missing-fantasy-people4-07" },
  { stem: "fp-silk-road-merchant", name: "비단길 대상인", faceId: "generated-faceset-missing-fantasy-people4-08" },
  { stem: "fp-tundra-bear-chieftain", name: "설원 부족 족장", faceId: "generated-faceset-missing-fantasy-people4-09" },
  { stem: "fp-aurora-veil-dancer", name: "오로라 무희", faceId: "generated-faceset-missing-fantasy-people4-10" },
  { stem: "fp-highland-falconer", name: "고원 매사냥꾼", faceId: "generated-faceset-missing-fantasy-people4-11" },
  { stem: "fp-reindeer-herder-girl", name: "설원 순록지기 소녀", faceId: "generated-faceset-missing-fantasy-people4-12" },
  { stem: "fp-atelier-violin-virtuoso", name: "궁정 바이올린 연주가", faceId: "generated-faceset-missing-fantasy-people4-13" },
  { stem: "fp-stained-glass-artisan", name: "스테인드글라스 유리공예가", faceId: "generated-faceset-missing-fantasy-people4-14" },
  { stem: "fp-emerald-lute-bard", name: "청록 모자 유랑 음유시인", faceId: "generated-faceset-missing-fantasy-people4-15" },
  { stem: "fp-royal-perfumer-lady", name: "왕실 조향사 숙녀", faceId: "generated-faceset-missing-fantasy-people5-00" },
  { stem: "fp-ruin-explorer-archaeologist", name: "고대 유적 고고학자", faceId: "generated-faceset-missing-fantasy-people5-01" },
  { stem: "fp-crimson-whip-tamer", name: "진홍 마수 조련사", faceId: "generated-faceset-missing-fantasy-people5-02" },
  { stem: "fp-jade-lotus-martial-artist", name: "비취 연꽃 권법가", faceId: "generated-faceset-missing-fantasy-people5-03" },
  { stem: "fp-tea-house-herbal-brewer", name: "약초 다관 여주인", faceId: "generated-faceset-missing-fantasy-people5-04" },
  { stem: "fp-sky-airship-captain", name: "천공 비공정 함장", faceId: "generated-faceset-missing-fantasy-people5-05" },
  { stem: "fp-aether-wing-navigator", name: "비공정 항법사", faceId: "generated-faceset-missing-fantasy-people5-06" },
  { stem: "fp-steam-boiler-machinist", name: "증기 기관 정비공", faceId: "generated-faceset-missing-fantasy-people5-07" },
  { stem: "fp-sky-signal-deckhand-kid", name: "비공정 신호수 소년", faceId: "generated-faceset-missing-fantasy-people5-08" },
  { stem: "fp-ancient-grove-archdruid", name: "고대수 대드루이드", faceId: "generated-faceset-missing-fantasy-people5-09" },
  { stem: "fp-moon-blossom-dryad-maiden", name: "꽃숲 수호 처녀", faceId: "generated-faceset-missing-fantasy-people5-10" },
  { stem: "fp-amber-apiary-beekeeper", name: "황금벌꿀 양봉가", faceId: "generated-faceset-missing-fantasy-people5-11" },
  { stem: "fp-mushroom-forager-sprite-kid", name: "버섯 채집꾼 소녀", faceId: "generated-faceset-missing-fantasy-people5-12" },
  { stem: "fp-mirage-scimitar-dervish", name: "사막 신기루 검무사", faceId: "generated-faceset-missing-fantasy-people5-13" },
  { stem: "fp-oasis-water-priestess", name: "오아시스 물의 무녀", faceId: "generated-faceset-missing-fantasy-people5-14" },
  { stem: "fp-caravan-camel-warden", name: "대상단 호위무사", faceId: "generated-faceset-missing-fantasy-people5-15" },
  { stem: "fp-sun-obelisk-scribe", name: "태양신전 서기관", faceId: "generated-faceset-missing-fantasy-people6-00" },
  { stem: "fp-crimson-velvet-vampire-lord", name: "진홍 밤의 귀족", faceId: "generated-faceset-missing-fantasy-people6-02" },
  { stem: "fp-graveyard-lantern-keeper", name: "묘지 등불지기", faceId: "generated-faceset-missing-fantasy-people6-03" },
  { stem: "fp-phantom-opera-soprano", name: "오페라 프리마돈나", faceId: "generated-faceset-missing-fantasy-people6-04" },
  { stem: "fp-royal-academy-dean", name: "왕립 학술원 학장", faceId: "generated-faceset-missing-fantasy-people6-05" },
  { stem: "fp-field-chirurgeon-medic", name: "왕립 구호 의무관", faceId: "generated-faceset-missing-fantasy-people6-06" },
  { stem: "fp-comet-observatory-astronomer", name: "혜성 관측소 천문학자", faceId: "generated-faceset-missing-fantasy-people6-07" },
  { stem: "fp-clockwork-automaton-steward", name: "태엽 자동인형 집사", faceId: "generated-faceset-missing-fantasy-people6-08" },
  { stem: "fp-windmill-grain-miller", name: "풍차 방앗간 주인", faceId: "generated-faceset-missing-fantasy-people6-09" },
  { stem: "fp-vineyard-sommelier-vintner", name: "포도원 소믈리에", faceId: "generated-faceset-missing-fantasy-people6-10" },
  { stem: "fp-orchard-shepherdess", name: "목장 양치기 처녀", faceId: "generated-faceset-missing-fantasy-people6-11" },
  { stem: "fp-town-courier-postboy", name: "마을 우편배달 소년", faceId: "generated-faceset-missing-fantasy-people6-12" },
  { stem: "fp-colosseum-lion-gladiator", name: "대투기장 검투사 챔피언", faceId: "generated-faceset-missing-fantasy-people6-13" },
  { stem: "fp-azure-pegasus-skyknight", name: "창공 페가수스 여기사", faceId: "generated-faceset-missing-fantasy-people6-14" },
  { stem: "fp-iron-cannoneer-bombardier", name: "강철 포병대 사수", faceId: "generated-faceset-missing-fantasy-people6-15" },
  { stem: "fp-tournament-herald-trumpeter", name: "마상시합 전령관", faceId: "generated-faceset-missing-fantasy-people7-00" },
  { stem: "fp-crimson-oni-samurai-ronin", name: "주홍 단풍 낭인 검객", faceId: "generated-faceset-missing-fantasy-people7-01" },
  { stem: "fp-celadon-fan-courtesan-dancer", name: "청자 부채 가희", faceId: "generated-faceset-missing-fantasy-people7-02" },
  { stem: "fp-obsidian-forge-weaponsmith", name: "화산 흑요석 대장장이", faceId: "generated-faceset-missing-fantasy-people7-03" },
  { stem: "fp-starlight-oracle-seer", name: "성운 신탁 예언자", faceId: "generated-faceset-missing-fantasy-people7-04" },
  { stem: "fp-young-harbor-fisherman", name: "포구 청년 어부", faceId: "generated-faceset-missing-fantasy-people7-05" },
  { stem: "fp-flower-basket-florist-girl", name: "꽃바구니 꽃집 소녀", faceId: "generated-faceset-missing-fantasy-people7-06" },
  { stem: "fp-hearth-knitting-grandma", name: "벽난로 뜨개질 할머니", faceId: "generated-faceset-missing-fantasy-people7-07" },
  { stem: "fp-ivory-lace-dress-lady", name: "순백 레이스 드레스 숙녀", faceId: "generated-faceset-missing-fantasy-people7-08" },
  { stem: "fp-fishmarket-matron-monger", name: "어물전 여주인 상인", faceId: "generated-faceset-missing-fantasy-people7-09" },
  { stem: "fp-armor-shop-master-belmont", name: "방어구점 주인 장인", faceId: "generated-faceset-missing-fantasy-people7-10" },
  { stem: "fp-general-store-shopkeeper", name: "만물상 도구점 주인", faceId: "generated-faceset-missing-fantasy-people7-11" },
  { stem: "fp-tailor-boutique-seamstress", name: "의상실 재단사 아가씨", faceId: "generated-faceset-missing-fantasy-people7-12" },
  { stem: "fp-butcher-smokehouse-grocer", name: "훈제 정육점 주인", faceId: "generated-faceset-missing-fantasy-people7-13" },
  { stem: "fp-pottery-kiln-craftsman", name: "도자기 가마 도공", faceId: "generated-faceset-missing-fantasy-people7-14" },
  { stem: "fp-cobbler-leather-shoemaker", name: "가죽 구두 노수선공", faceId: "generated-faceset-missing-fantasy-people7-15" },
  { stem: "fp-silver-crossbow-witchhunter", name: "은화살 마녀사냥꾼", faceId: "generated-faceset-missing-fantasy-people6-01" },
  { stem: "fp-clocktower-watchmaker-elder", name: "시계탑 노시계공", faceId: "generated-faceset-missing-fantasy-people8-00" },
  { stem: "fp-inn-warm-hostess-matron", name: "여관 안주인 아주머니", faceId: "generated-faceset-missing-fantasy-people8-01" },
  { stem: "fp-town-well-washerwoman", name: "우물가 빨래터 아낙", faceId: "generated-faceset-missing-fantasy-people8-02" },
  { stem: "fp-orchard-apple-farmer", name: "사과밭 과수원 농부", faceId: "generated-faceset-missing-fantasy-people8-03" },
  { stem: "fp-dairy-cheese-maid", name: "목장 치즈 아가씨", faceId: "generated-faceset-missing-fantasy-people8-04" },
  { stem: "fp-village-midwife-grandma", name: "약초방 산파 할머니", faceId: "generated-faceset-missing-fantasy-people8-05" },
  { stem: "fp-street-apple-urchin-boy", name: "장터 심부름꾼 소년", faceId: "generated-faceset-missing-fantasy-people8-06" },
  { stem: "fp-ribbon-schoolgirl-pupil", name: "글방 책가방 소녀", faceId: "generated-faceset-missing-fantasy-people8-07" },
  { stem: "fp-lantern-night-watchman", name: "야경꾼 순찰 경비", faceId: "generated-faceset-missing-fantasy-people8-08" },
  { stem: "fp-pawnbroker-antique-appraiser", name: "골동품 감정사 상인", faceId: "generated-faceset-missing-fantasy-people8-09" },
  { stem: "fp-honey-candle-chandler", name: "밀랍 양초 공방녀", faceId: "generated-faceset-missing-fantasy-people8-10" },
  { stem: "fp-stone-bridge-mason", name: "석조 다리 석공", faceId: "generated-faceset-missing-fantasy-people8-11" },
  { stem: "fp-herb-garden-grandpa", name: "약초원 원예 할아버지", faceId: "generated-faceset-missing-fantasy-people8-12" },
  { stem: "fp-crimson-lance-cavalier", name: "적창 기병대 기사", faceId: "generated-faceset-missing-fantasy-people8-13" },
  { stem: "fp-silver-shield-hospitaller", name: "은방패 구호기사", faceId: "generated-faceset-missing-fantasy-people8-14" },
  { stem: "fp-emerald-feather-musketeer", name: "청록 깃털 총사", faceId: "generated-faceset-missing-fantasy-people8-15" },
  { stem: "fp-royal-court-chamberlain", name: "왕실 의전 시종관", faceId: "generated-faceset-missing-fantasy-people9-00" },
  { stem: "fp-velvet-duchess-noblewoman", name: "자수정 공작부인", faceId: "generated-faceset-missing-fantasy-people9-01" },
  { stem: "fp-young-viscount-heir", name: "젊은 자작 도련님", faceId: "generated-faceset-missing-fantasy-people9-02" },
  { stem: "fp-noble-governess-tutor", name: "귀족 저택 가정교사", faceId: "generated-faceset-missing-fantasy-people9-03" },
  { stem: "fp-castle-scullery-maid", name: "성채 저택 메이드", faceId: "generated-faceset-missing-fantasy-people9-04" },
  { stem: "fp-head-housekeeper-matron", name: "저택 총괄 메이드장", faceId: "generated-faceset-missing-fantasy-people9-05" },
  { stem: "fp-royal-treasurer-magistrate", name: "왕립 재무관 판관", faceId: "generated-faceset-missing-fantasy-people9-06" },
  { stem: "fp-guild-master-veteran", name: "모험가 길드 총단장", faceId: "generated-faceset-missing-fantasy-people9-07" },
  { stem: "fp-cartographer-mapmaker", name: "왕립 지도제작사", faceId: "generated-faceset-missing-fantasy-people9-08" },
  { stem: "fp-carrier-pigeon-keeper", name: "전서구 통신병 소녀", faceId: "generated-faceset-missing-fantasy-people9-09" },
  { stem: "fp-royal-falcon-huntress", name: "왕실 숲 여사냥꾼", faceId: "generated-faceset-missing-fantasy-people9-10" },
  { stem: "fp-prison-iron-jailer", name: "지하감옥 철쇠 간수장", faceId: "generated-faceset-missing-fantasy-people9-11" },
  { stem: "fp-tax-collector-bailiff", name: "영지 징세관 집달관", faceId: "generated-faceset-missing-fantasy-people9-12" },
  { stem: "fp-court-portrait-painter", name: "궁정 초상화 화가", faceId: "generated-faceset-missing-fantasy-people9-13" },
  { stem: "fp-heraldic-banner-squire", name: "기사단 견습 종자 소년", faceId: "generated-faceset-missing-fantasy-people9-14" },
  { stem: "fp-emerald-diplomat-envoy", name: "에메랄드 외교 특사", faceId: "generated-faceset-missing-fantasy-people9-15" },
  { stem: "fp-ivory-tower-chronicler", name: "상아탑 연대기 사관", faceId: "generated-faceset-missing-fantasy-people10-00" },
  { stem: "fp-bounty-board-clerk", name: "현상수배소 기록 서기", faceId: "generated-faceset-missing-fantasy-people10-01" },
  { stem: "fp-veteran-shieldmaiden", name: "백전노장 방패 여전사", faceId: "generated-faceset-missing-fantasy-people10-02" },
  { stem: "fp-royal-gardener-topiarist", name: "왕실 온실 정원사", faceId: "generated-faceset-missing-fantasy-people10-03" },
  { stem: "fp-retired-blade-grandmaster", name: "은퇴한 검성 노사부", faceId: "generated-faceset-missing-fantasy-people10-04" },
  { stem: "fp-dwarven-brewmaster-innkeep", name: "드워프 맥주 양조장인", faceId: "generated-faceset-missing-fantasy-people10-05" },
  { stem: "fp-dwarven-gemcutter-smith", name: "드워프 보석세공 여장인", faceId: "generated-faceset-missing-fantasy-people10-06" },
  { stem: "fp-high-elf-moon-enchanter", name: "하이엘프 달빛 부여술사", faceId: "generated-faceset-missing-fantasy-people10-07" },
  { stem: "fp-wood-elf-herbal-warden", name: "우드엘프 약초 파수꾼", faceId: "generated-faceset-missing-fantasy-people10-08" },
  { stem: "fp-halfling-pie-baker", name: "하플링 파이 제빵사", faceId: "generated-faceset-missing-fantasy-people10-09" },
  { stem: "fp-wolfkin-tribal-tracker", name: "청랑 수인 정찰병", faceId: "generated-faceset-missing-fantasy-people10-10" },
  { stem: "fp-foxfolk-shrine-mystic", name: "여우 수인 영술사", faceId: "generated-faceset-missing-fantasy-people10-11" },
  { stem: "fp-lionheart-beast-brawler", name: "황금갈기 수인 투사", faceId: "generated-faceset-missing-fantasy-people10-12" },
  { stem: "fp-horned-tiefling-warlock", name: "흑각 마족 계약술사", faceId: "generated-faceset-missing-fantasy-people10-13" },
  { stem: "fp-astral-rune-enchanter", name: "별빛 룬 각인사", faceId: "generated-faceset-missing-fantasy-people10-14" },
  { stem: "fp-alchemical-homunculus-girl", name: "연금 호문쿨루스 소녀", faceId: "generated-faceset-missing-fantasy-people10-15" },
  { stem: "fp-abjuration-barrier-mage", name: "결계 방호 마도사", faceId: "generated-faceset-missing-fantasy-people11-00" },
  { stem: "fp-verdant-botanist-witch", name: "초록 온실 식물마녀", faceId: "generated-faceset-missing-fantasy-people11-01" },
  { stem: "fp-sun-temple-paladin-elder", name: "태양신전 원로 성기사", faceId: "generated-faceset-missing-fantasy-people11-02" },
  { stem: "fp-cathedral-choir-sister", name: "대성당 성가대 수녀", faceId: "generated-faceset-missing-fantasy-people11-03" },
  { stem: "fp-belltower-blind-monk", name: "산사 종루 노승려", faceId: "generated-faceset-missing-fantasy-people11-04" },
  { stem: "fp-crystal-diviner-medium", name: "수정구 점술사 여인", faceId: "generated-faceset-missing-fantasy-people11-05" },
  { stem: "fp-scroll-ink-calligrapher", name: "마법 두루마리 필사가", faceId: "generated-faceset-missing-fantasy-people11-06" },
  { stem: "fp-wand-crafter-artificer", name: "마법지팡이 세공 장인", faceId: "generated-faceset-missing-fantasy-people11-07" },
  { stem: "fp-clockwork-core-mechanist", name: "마도 태엽 기공사", faceId: "generated-faceset-missing-fantasy-people11-08" },
  { stem: "fp-harbor-lighthouse-keeper", name: "해안 절벽 등대지기", faceId: "generated-faceset-missing-fantasy-people11-09" },
  { stem: "fp-ship-quartermaster-mate", name: "범선 일등 항해사", faceId: "generated-faceset-missing-fantasy-people11-10" },
  { stem: "fp-wharf-rope-netmaker", name: "부두 그물 직조 아낙", faceId: "generated-faceset-missing-fantasy-people11-12" },
  { stem: "fp-desert-nomad-geomancer", name: "사막 유목 풍수사", faceId: "generated-faceset-missing-fantasy-people11-13" },
  { stem: "fp-sand-glass-merchant-lady", name: "오아시스 유리병 여상인", faceId: "generated-faceset-missing-fantasy-people11-14" },
  { stem: "fp-golden-bazaar-jeweler", name: "황금 바자르 보석상", faceId: "generated-faceset-missing-fantasy-people11-15" },
  { stem: "fp-tropical-spice-trader", name: "남해 향신료 무역상", faceId: "generated-faceset-missing-fantasy-people11-11" },
  { stem: "fp-steppe-horse-archer", name: "대초원 기마 궁수", faceId: "generated-faceset-missing-fantasy-people12-00" },
  { stem: "fp-steppe-eagle-shaman-elder", name: "초원 독수리 노샤먼", faceId: "generated-faceset-missing-fantasy-people12-01" },
  { stem: "fp-northern-fjord-skald", name: "북방 피오르드 음유전사", faceId: "generated-faceset-missing-fantasy-people12-02" },
  { stem: "fp-frost-fur-trapper", name: "설원 모피 사냥꾼", faceId: "generated-faceset-missing-fantasy-people12-03" },
  { stem: "fp-hotspring-ryokan-landlady", name: "온천 여관 여장", faceId: "generated-faceset-missing-fantasy-people12-04" },
  { stem: "fp-bamboo-flute-minstrel", name: "청죽 피리 유랑 악사", faceId: "generated-faceset-missing-fantasy-people12-05" },
  { stem: "fp-imperial-jade-mandarin", name: "동방 비취 어사 관료", faceId: "generated-faceset-missing-fantasy-people12-06" },
  { stem: "fp-crimson-spear-ashigaru", name: "동방 성문 파수 포졸", faceId: "generated-faceset-missing-fantasy-people12-07" },
  { stem: "fp-silk-embroidery-weaver", name: "비단 자수 직녀", faceId: "generated-faceset-missing-fantasy-people12-08" },
  { stem: "fp-mountain-tea-porter", name: "고산 차밭 청년 일꾼", faceId: "generated-faceset-missing-fantasy-people12-09" },
  { stem: "fp-celestial-talismans-taoist", name: "방울 부적 도사", faceId: "generated-faceset-missing-fantasy-people12-10" },
  { stem: "fp-glacier-sled-youth", name: "빙하 썰매꾼 청년", faceId: "generated-faceset-missing-fantasy-people12-11" },
  { stem: "fp-volcano-sulfur-alchemist", name: "화산 유황 연금사", faceId: "generated-faceset-missing-fantasy-people12-12" },
  { stem: "fp-treasure-chest-locksmith", name: "보물상자 자물쇠 장인", faceId: "generated-faceset-missing-fantasy-people12-13" },
  { stem: "fp-dungeon-torch-guide", name: "미궁 등불 길잡이", faceId: "generated-faceset-missing-fantasy-people12-14" },
  { stem: "fp-monster-butcher-cook", name: "미궁 야영지 요리사", faceId: "generated-faceset-missing-fantasy-people12-15" },
  { stem: "fp-relic-appraiser-girl", name: "고대유물 감정사 소녀", faceId: "generated-faceset-missing-fantasy-people13-00" },
  { stem: "fp-twin-dagger-acrobat", name: "유랑단 곡예 무용수", faceId: "generated-faceset-missing-fantasy-people13-01" },
  { stem: "fp-plague-herb-censer-nun", name: "향로 정화 수녀", faceId: "generated-faceset-missing-fantasy-people13-02" },
  { stem: "fp-wandering-puppet-master", name: "유랑 인형극 단장", faceId: "generated-faceset-missing-fantasy-people13-03" },
  { stem: "fp-forest-charcoal-burner", name: "참나무 숲 나무꾼", faceId: "generated-faceset-missing-fantasy-people13-04" },
  { stem: "fp-river-ferryman-boatman", name: "나루터 강 뱃사공", faceId: "generated-faceset-missing-fantasy-people13-05" },
  { stem: "fp-bridal-bouquet-maiden", name: "봄축제 화관 아가씨", faceId: "generated-faceset-missing-fantasy-people13-06" },
  { stem: "fp-midnight-crow-courier", name: "밤까마귀 비밀 전령", faceId: "generated-faceset-missing-fantasy-people13-07" },
];
const fantasyPeoplePortraits = FANTASY_PEOPLE_PORTRAIT_SETS.flatMap((set) => {
  const setId = `shared-${set.stem}-expressions`;
  return SHARED_PORTRAIT_MODES.map((mode) => ({
    id: sharedPortraitId(setId, mode, "base"),
    name: `${set.name} · ${MODE_LABELS[mode]} ${SHARED_PORTRAIT_EXPRESSION_LABELS.base}`,
    path: `assets/shared/portraits/${set.stem}/${mode}-base.png`,
    setId,
    mode,
    expression: "base" as const,
    rendering: "pixel" as const,
  }));
});
/**
 * Heroes·Wizarding·ScarloxyPeople 1~14 칩셋의 짝 흉상·전신 도트 초상(2026-11-30, 72px 흉상·144px 전신·24색 이진 알파).
 * 48×48 짝 얼굴(generated-faceset-missing-*)과 1:1 쌍이며 기본 표정(base) 2종(bust/full)을 제공한다.
 */
export const PAIRED_CHARSET_PORTRAIT_SETS: readonly {
  readonly stem: string;
  readonly name: string;
  readonly faceId: string;
}[] = [
  { stem: "hr-tt-amphibian-knight", name: "양서 기사", faceId: "generated-faceset-missing-heroes1-00" },
  { stem: "hr-tt-stone-age-girl", name: "원시 전사 소녀", faceId: "generated-faceset-missing-heroes1-01" },
  { stem: "hr-tt-spell-girl", name: "마법사 소녀", faceId: "generated-faceset-missing-heroes1-02" },
  { stem: "hr-tt-scrap-robot", name: "고철 로봇", faceId: "generated-faceset-missing-heroes1-03" },
  { stem: "hr-iw-rogue-scout", name: "도적 정찰병", faceId: "generated-faceset-missing-heroes1-04" },
  { stem: "hr-iw-spell-girl", name: "연보라 마법사", faceId: "generated-faceset-missing-heroes1-05" },
  { stem: "hr-iw-old-general", name: "노장군", faceId: "generated-faceset-missing-heroes1-06" },
  { stem: "hr-iw-stage-singer", name: "무대 가수", faceId: "generated-faceset-missing-heroes1-07" },
  { stem: "sc-officer-navy", name: "경찰관 · 남색 제복", faceId: "generated-faceset-missing-scarloxy-people3-00" },
  { stem: "sc-researcher-white", name: "연구원 · 흰 가운", faceId: "generated-faceset-missing-scarloxy-people3-01" },
  { stem: "sc-nurse-white", name: "간호사 · 분홍 머리 흰 드레스", faceId: "generated-faceset-missing-scarloxy-people3-02" },
  { stem: "sc-grunt-black", name: "단원 · 검은 코트(남)", faceId: "generated-faceset-missing-scarloxy-people3-03" },
  { stem: "sc-grunt-black-f", name: "단원 · 검은 코트(여)", faceId: "generated-faceset-missing-scarloxy-people3-04" },
  { stem: "sc-fisher-khaki", name: "낚시꾼 · 카키 모자", faceId: "generated-faceset-missing-scarloxy-people3-05" },
  { stem: "sc-camper-straw", name: "캠퍼 · 밀짚모자", faceId: "generated-faceset-missing-scarloxy-people3-06" },
  { stem: "sc-hiker-brown", name: "등산가 · 갈색 모자", faceId: "generated-faceset-missing-scarloxy-people3-07" },
  { stem: "sc-bugcatcher-green", name: "곤충채집 소년", faceId: "generated-faceset-missing-scarloxy-people3-08" },
  { stem: "sc-forester-green", name: "숲지기 · 초록 튜닉", faceId: "generated-faceset-missing-scarloxy-people3-09" },
  { stem: "sc-explorer-f-khaki", name: "탐험가 · 황토 옷(여)", faceId: "generated-faceset-missing-scarloxy-people3-10" },
  { stem: "sc-rival-red", name: "라이벌 · 붉은 모자", faceId: "generated-faceset-missing-scarloxy-people3-11" },
  { stem: "sc-trainer-f-pink", name: "여자 트레이너 · 분홍 재킷", faceId: "generated-faceset-missing-scarloxy-people3-12" },
  { stem: "sc-schoolgirl-navy", name: "여학생 · 남색 리본", faceId: "generated-faceset-missing-scarloxy-people3-13" },
  { stem: "sc-priestess-white", name: "신관 · 청록 로브", faceId: "generated-faceset-missing-scarloxy-people3-14" },
  { stem: "sc-boss-ice", name: "얼음 도장 보스", faceId: "generated-faceset-missing-scarloxy-people3-15" },
  { stem: "sc-boss-electric", name: "전기 도장 보스", faceId: "generated-faceset-missing-scarloxy-people4-00" },
  { stem: "sc-boss-rock", name: "바위 도장 보스", faceId: "generated-faceset-missing-scarloxy-people4-01" },
  { stem: "sc-boss-esper", name: "에스퍼 도장 보스", faceId: "generated-faceset-missing-scarloxy-people4-02" },
  { stem: "sc-kid-blonde", name: "어린이 · 금발 갈래머리", faceId: "generated-faceset-missing-scarloxy-people4-03" },
  { stem: "sc-beach-bikini", name: "해변 관광객", faceId: "generated-faceset-missing-scarloxy-people4-04" },
  { stem: "sc-doctor", name: "박사 · 흰 가운", faceId: "generated-faceset-missing-scarloxy-people4-05" },
  { stem: "sc-student-m", name: "학생 · 흰 셔츠 붉은 넥타이(남)", faceId: "generated-faceset-missing-scarloxy-people4-06" },
  { stem: "sc-chef", name: "요리사 · 높은 흰 모자", faceId: "generated-faceset-missing-scarloxy-people4-07" },
  { stem: "sc-ranger", name: "레인저 · 초록 챙 모자", faceId: "generated-faceset-missing-scarloxy-people4-08" },
  { stem: "sc-clerk-m", name: "점원 · 청록 캡·앞치마(남)", faceId: "generated-faceset-missing-scarloxy-people4-09" },
  { stem: "sc-clerk-f", name: "점원 · 하늘색 리본·앞치마(여)", faceId: "generated-faceset-missing-scarloxy-people4-10" },
  { stem: "wz-elder-wandmaker", name: "노년 지팡이 장인", faceId: "generated-faceset-missing-wizarding1-00" },
  { stem: "wz-trial-student", name: "지팡이 시험 학생", faceId: "generated-faceset-missing-wizarding1-01" },
  { stem: "wz-potions-master", name: "마법약 교사", faceId: "generated-faceset-missing-wizarding1-02" },
  { stem: "wz-potions-student", name: "마법약 학생", faceId: "generated-faceset-missing-wizarding1-03" },
  { stem: "wz-potions-assistant", name: "마법약 조교", faceId: "generated-faceset-missing-wizarding1-04" },
  { stem: "wz-student-gryffindor", name: "그리핀도르 학생", faceId: "generated-faceset-missing-wizarding1-05" },
  { stem: "wz-student-slytherin", name: "슬리데린 학생", faceId: "generated-faceset-missing-wizarding1-06" },
  { stem: "wz-student-ravenclaw", name: "래번클로 학생", faceId: "generated-faceset-missing-wizarding1-07" },
  { stem: "wz-student-hufflepuff", name: "후플푸프 학생", faceId: "generated-faceset-missing-wizarding1-08" },
  { stem: "wz-professor", name: "교수", faceId: "generated-faceset-missing-wizarding1-09" },
  { stem: "wz-caretaker", name: "성 관리인", faceId: "generated-faceset-missing-wizarding1-10" },
  { stem: "wz-librarian", name: "사서", faceId: "generated-faceset-missing-wizarding1-11" },
  { stem: "wz-owlpost-student", name: "부엉이 우편 담당 학생", faceId: "generated-faceset-missing-wizarding1-12" },
  { stem: "wz-winter-postman", name: "겨울 마법 우편 배달원", faceId: "generated-faceset-missing-wizarding1-13" },
  { stem: "wz-potions-apron", name: "마법약 앞치마 학생", faceId: "generated-faceset-missing-wizarding1-14" },
  { stem: "wz-gear-mechanic", name: "기어 정비사", faceId: "generated-faceset-missing-wizarding1-15" },
  { stem: "wz-carriage-guide", name: "마차 승차 안내인", faceId: "generated-faceset-missing-wizarding2-00" },
  { stem: "wz-travel-student", name: "여행 망토 학생", faceId: "generated-faceset-missing-wizarding2-01" },
  { stem: "wz-earmuff-student", name: "귀마개 약초학 학생", faceId: "generated-faceset-missing-wizarding2-02" },
  { stem: "wz-greenhouse-professor", name: "온실 담당 교수", faceId: "generated-faceset-missing-wizarding2-03" },
  { stem: "wz-night-healer", name: "야간 치료사", faceId: "generated-faceset-missing-wizarding2-04" },
  { stem: "wz-bandaged-patient", name: "붕대 환자", faceId: "generated-faceset-missing-wizarding2-05" },
  { stem: "wz-quidditch-gryffindor", name: "퀴디치 선수 (그리핀도르)", faceId: "generated-faceset-missing-wizarding2-06" },
  { stem: "wz-quidditch-slytherin", name: "퀴디치 선수 (슬리데린)", faceId: "generated-faceset-missing-wizarding2-07" },
  { stem: "wz-quidditch-ravenclaw", name: "퀴디치 선수 (래번클로)", faceId: "generated-faceset-missing-wizarding2-08" },
  { stem: "wz-quidditch-hufflepuff", name: "퀴디치 선수 (후플푸프)", faceId: "generated-faceset-missing-wizarding2-09" },
  { stem: "wz-boat-guide", name: "보트 안내인", faceId: "generated-faceset-missing-wizarding2-10" },
  { stem: "wz-rowing-student", name: "노 젓는 학생", faceId: "generated-faceset-missing-wizarding2-11" },
  { stem: "wz-honeydukes-packer", name: "허니듀크 포장 작업자", faceId: "generated-faceset-missing-wizarding2-12" },
  { stem: "wz-wand-clerk", name: "마법 상점 직원", faceId: "generated-faceset-missing-wizarding2-13" },
  { stem: "wz-cre-owl-barn", name: "헛간부엉이 (걷기 시트)", faceId: "generated-faceset-missing-wizarding2-14" },
  { stem: "wz-cre-owl-eagle", name: "수리부엉이 (걷기 시트)", faceId: "generated-faceset-missing-wizarding2-15" },
  { stem: "wz-cre-owl-snowy", name: "흰부엉이 (걷기 시트)", faceId: "generated-faceset-missing-wizarding3-00" },
  { stem: "wz-cre-mandrake", name: "맨드레이크", faceId: "generated-faceset-missing-wizarding3-01" },
  { stem: "wz-cre-frog", name: "초콜릿 개구리", faceId: "generated-faceset-missing-wizarding3-02" },
  { stem: "sc-peddler", name: "행상인 · 갈색 둥근 모자", faceId: "generated-faceset-missing-scarloxy-people4-11" },
  { stem: "sc-swimmer-m", name: "수영 선수 · 파란 수영모(남)", faceId: "generated-faceset-missing-scarloxy-people4-12" },
  { stem: "sc-swimmer-f", name: "수영 선수 · 분홍 수영모(여)", faceId: "generated-faceset-missing-scarloxy-people4-13" },
  { stem: "sc-sailor", name: "뱃사람 · 흰 선원 모자", faceId: "generated-faceset-missing-scarloxy-people4-14" },
  { stem: "sc-lifeguard", name: "인명구조원 · 흰 선캡 붉은 십자", faceId: "generated-faceset-missing-scarloxy-people4-15" },
  { stem: "sc-elder-m", name: "노인 · 흰 머리(남)", faceId: "generated-faceset-missing-scarloxy-people5-00" },
  { stem: "sc-elder-f", name: "노인 · 회색 머리 보라 숄(여)", faceId: "generated-faceset-missing-scarloxy-people5-01" },
  { stem: "sc-villager-m", name: "마을 아저씨 · 갈색 납작모자", faceId: "generated-faceset-missing-scarloxy-people5-02" },
  { stem: "sc-villager-f", name: "마을 아주머니 · 하늘색 머릿수건 앞치마", faceId: "generated-faceset-missing-scarloxy-people5-03" },
  { stem: "sc-villager-boy", name: "마을 소년 · 초록 민소매", faceId: "generated-faceset-missing-scarloxy-people5-04" },
  { stem: "sc-kid-raincoat", name: "우비 어린이 · 노란 후드", faceId: "generated-faceset-missing-scarloxy-people5-05" },
  { stem: "sc-kid-girl", name: "어린이 · 붉은 리본 분홍 원피스(여)", faceId: "generated-faceset-missing-scarloxy-people5-06" },
  { stem: "sc-fortune-teller", name: "점쟁이 · 노란 터번 보라 로브", faceId: "generated-faceset-missing-scarloxy-people5-07" },
  { stem: "sc-boss-ground", name: "땅 도장 보스", faceId: "generated-faceset-missing-scarloxy-people5-08" },
  { stem: "sc-boss-fire", name: "불 도장 보스(검은 코트)", faceId: "generated-faceset-missing-scarloxy-people5-09" },
  { stem: "sc-boss-water", name: "물 도장 보스(청록 머리)", faceId: "generated-faceset-missing-scarloxy-people5-10" },
  { stem: "sc-boss-fighting", name: "격투 도장 보스", faceId: "generated-faceset-missing-scarloxy-people5-11" },
  { stem: "sc-boss-flying", name: "비행 도장 보스", faceId: "generated-faceset-missing-scarloxy-people5-12" },
  { stem: "sc-boss-poison", name: "독 도장 보스", faceId: "generated-faceset-missing-scarloxy-people5-13" },
  { stem: "sc-boss-bug", name: "벌레 도장 보스", faceId: "generated-faceset-missing-scarloxy-people5-14" },
  { stem: "sc-boss-ghost", name: "고스트 도장 보스", faceId: "generated-faceset-missing-scarloxy-people5-15" },
  { stem: "sc-boss-steel", name: "강철 도장 보스", faceId: "generated-faceset-missing-scarloxy-people6-00" },
  { stem: "sc-boss-dragon", name: "드래곤 도장 보스", faceId: "generated-faceset-missing-scarloxy-people6-01" },
  { stem: "sc-student-blazer", name: "남학생 · 회색 블레이저 붉은 넥타이", faceId: "generated-faceset-missing-scarloxy-people6-02" },
  { stem: "sc-station", name: "역무원 · 남색 제복 붉은 띠 모자", faceId: "generated-faceset-missing-scarloxy-people6-03" },
  { stem: "sc-courier", name: "배달원 · 붉은 캡 노란 제복", faceId: "generated-faceset-missing-scarloxy-people6-04" },
  { stem: "sc-lab-assistant-m", name: "연구소 조수(남) · 회백 가운", faceId: "generated-faceset-missing-scarloxy-people6-09" },
  { stem: "sc-rancher", name: "목장 주인 · 카우보이 모자", faceId: "generated-faceset-missing-scarloxy-people6-10" },
  { stem: "sc-breeder", name: "사육사 · 노란 두건 갈색 앞치마", faceId: "generated-faceset-missing-scarloxy-people6-11" },
  { stem: "sc-lighthouse", name: "등대지기 · 노란 우비", faceId: "generated-faceset-missing-scarloxy-people6-05" },
  { stem: "sc-fishing-contest", name: "낚시 대회 참가자 · 베이지 버킷햇", faceId: "generated-faceset-missing-scarloxy-people6-06" },
  { stem: "sc-capture-contest", name: "포획 대회 참가자 · 노란 바이저", faceId: "generated-faceset-missing-scarloxy-people6-07" },
  { stem: "sc-lab-assistant", name: "연구소 조수 · 하늘색 머리띠 가운(여)", faceId: "generated-faceset-missing-scarloxy-people6-08" },
  { stem: "sc-chef-f", name: "요리사 · 높은 흰 모자(여)", faceId: "generated-faceset-missing-scarloxy-people6-12" },
  { stem: "sc-ball-boy", name: "야구 소년 · 남색 캡", faceId: "generated-faceset-missing-scarloxy-people6-13" },
  { stem: "sc-surfer", name: "서퍼 · 금발 하늘색 상의", faceId: "generated-faceset-missing-scarloxy-people6-14" },
  { stem: "sc-gymnast", name: "체조 소년 · 노란 상의", faceId: "generated-faceset-missing-scarloxy-people6-15" },
  { stem: "sc-photographer", name: "사진가 · 붉은 캡 회색 조끼", faceId: "generated-faceset-missing-scarloxy-people7-00" },
  { stem: "sc-picnic-girl", name: "소풍 소녀 · 분홍 머리", faceId: "generated-faceset-missing-scarloxy-people7-01" },
  { stem: "sc-cap-girl", name: "캡 소녀 · 자주 캡", faceId: "generated-faceset-missing-scarloxy-people7-02" },
  { stem: "sc-rookie-boy", name: "신입 트레이너(소년) · 남색 모자", faceId: "generated-faceset-missing-scarloxy-people7-03" },
  { stem: "sc-mix01-blond-maroon-hoodie", name: "금발 소년 · 팥색 십자 후드", faceId: "generated-faceset-missing-scarloxy-people7-04" },
  { stem: "sc-mix02-teal-orange-vest", name: "청록 머리 · 주황 조끼 초록 반바지", faceId: "generated-faceset-missing-scarloxy-people7-05" },
  { stem: "sc-mix03-purple-mint-hoodie", name: "보라 머리 · 민트 십자 후드", faceId: "generated-faceset-missing-scarloxy-people7-06" },
  { stem: "sc-mix04-gray-white-tank", name: "회청 머리 · 흰 탱크톱", faceId: "generated-faceset-missing-scarloxy-people7-07" },
  { stem: "sc-mix05-tan-green-hoodie", name: "황갈 머리 소녀 · 연두 줄무늬 후드", faceId: "generated-faceset-missing-scarloxy-people7-08" },
  { stem: "sc-mix06-red-green-hoodie", name: "붉은 머리 · 초록 줄무늬 후드", faceId: "generated-faceset-missing-scarloxy-people7-09" },
  { stem: "sc-mix07-purple-buns-teal", name: "보라 올림머리 소녀 · 청록 상의", faceId: "generated-faceset-missing-scarloxy-people7-10" },
  { stem: "sc-mix08-auburn-white-tank", name: "적갈 머리 · 흰 탱크톱 보라 띠", faceId: "generated-faceset-missing-scarloxy-people7-11" },
  { stem: "sc-mix09-brown-purple-hoodie", name: "갈색 머리 · 보라 줄무늬 후드", faceId: "generated-faceset-missing-scarloxy-people7-12" },
  { stem: "sc-mix10-olive-red-jacket", name: "올리브 머리 · 붉은 재킷 흰 탱크톱", faceId: "generated-faceset-missing-scarloxy-people7-13" },
  { stem: "sc-mix11-blue-cap-olive", name: "파란 캡 · 올리브 십자 상의", faceId: "generated-faceset-missing-scarloxy-people7-14" },
  { stem: "sc-mix12-brown-round-hat", name: "갈색 둥근 모자 · 연두 티셔츠", faceId: "generated-faceset-missing-scarloxy-people7-15" },
  { stem: "sc-mix13-white-hair-teal", name: "흰 머리 · 청록 십자 상의", faceId: "generated-faceset-missing-scarloxy-people8-00" },
  { stem: "sc-mix14-brown-cyan-vest", name: "갈색 머리 · 하늘색 조끼", faceId: "generated-faceset-missing-scarloxy-people8-01" },
  { stem: "sc-mix15-blond-blue-vest", name: "금발 · 파란 조끼", faceId: "generated-faceset-missing-scarloxy-people8-02" },
  { stem: "sc-mix16-teal-khaki-girl", name: "청록 머리 소녀 · 카키 줄무늬 상의", faceId: "generated-faceset-missing-scarloxy-people8-03" },
  { stem: "sc-mix17-navy-cap-green", name: "남색 캡 · 초록 십자 상의", faceId: "generated-faceset-missing-scarloxy-people8-04" },
  { stem: "sc-mix18-plum-pink-top", name: "자주 머리 · 분홍 십자 상의", faceId: "generated-faceset-missing-scarloxy-people8-05" },
  { stem: "sc-mix19-teal-cap-yellow", name: "청록 캡 · 노란 상의", faceId: "generated-faceset-missing-scarloxy-people8-06" },
  { stem: "sc-mix20-brown-sky-tee", name: "갈색 머리 · 하늘색 반팔", faceId: "generated-faceset-missing-scarloxy-people8-07" },
  { stem: "sc-mix21-black-hat-red-stripe", name: "검은 모자 · 붉은 줄무늬 상의", faceId: "generated-faceset-missing-scarloxy-people8-08" },
  { stem: "sc-mix22-navy-hair-brown-top", name: "남청 머리 · 갈색 십자 상의", faceId: "generated-faceset-missing-scarloxy-people8-09" },
  { stem: "sc-astra-mom", name: "아스트라 엄마", faceId: "generated-faceset-missing-scarloxy-people8-10" },
  { stem: "sc-astra-professor", name: "아스트라 천문박사", faceId: "generated-faceset-missing-scarloxy-people8-11" },
  { stem: "sc-astra-hero", name: "아스트라 주인공", faceId: "generated-faceset-missing-scarloxy-people8-12" },
  { stem: "sc-astra-nurse", name: "아스트라 센터 직원", faceId: "generated-faceset-missing-scarloxy-people8-13" },
  { stem: "ud-1-0", name: "감염된 시민 좀비", faceId: "generated-faceset-missing-undead1-00" },
  { stem: "ud-1-1", name: "감염된 여학생 좀비", faceId: "generated-faceset-missing-undead1-01" },
  { stem: "ud-1-2", name: "감염된 직장인 좀비", faceId: "generated-faceset-missing-undead1-02" },
  { stem: "ud-1-3", name: "감염된 경찰관 좀비", faceId: "generated-faceset-missing-undead1-03" },
  { stem: "ud-1-4", name: "방호복 생물재해 좀비", faceId: "generated-faceset-missing-undead1-04" },
  { stem: "ud-1-5", name: "폐병원 간호사 좀비", faceId: "generated-faceset-missing-undead1-05" },
  { stem: "ud-1-6", name: "변이 거구 좀비", faceId: "generated-faceset-missing-undead1-06" },
  { stem: "ud-1-7", name: "굶주린 구울 추적자", faceId: "generated-faceset-missing-undead1-07" },
  { stem: "ud-2-0", name: "역병 걸린 마을 좀비", faceId: "generated-faceset-missing-undead1-08" },
  { stem: "ud-2-1", name: "타락한 망자 기사", faceId: "generated-faceset-missing-undead1-09" },
  { stem: "ud-2-2", name: "해골 보병 전사", faceId: "generated-faceset-missing-undead1-10" },
  { stem: "ud-2-3", name: "해골 숲 사수", faceId: "generated-faceset-missing-undead1-11" },
  { stem: "ud-2-4", name: "고대 사막 미라", faceId: "generated-faceset-missing-undead1-12" },
  { stem: "ud-2-5", name: "부적 붙은 강시", faceId: "generated-faceset-missing-undead1-13" },
  { stem: "ud-2-6", name: "통곡의 밴시 망령", faceId: "generated-faceset-missing-undead1-14" },
  { stem: "ud-2-7", name: "기워 만든 누더기 골렘", faceId: "generated-faceset-missing-undead1-15" },
  { stem: "rtp-actor3-5", name: "무도가", faceId: "generated-faceset-missing-people-10" },
  { stem: "rtp-actor4-5", name: "금발 남성 갑옷 전사", faceId: "generated-faceset-missing-party-people-00" },
  { stem: "rtp-people2-0", name: "중절모 신사", faceId: "generated-faceset-missing-party-people-01" },
  { stem: "rtp-people2-4", name: "닌자 소녀", faceId: "generated-faceset-missing-people-00" },
  { stem: "rtp-people4-0", name: "빵모자 아이", faceId: "generated-faceset-missing-party-people-02" },
  { stem: "rtp-people4-1", name: "삐쭉머리 남자아이", faceId: "generated-faceset-missing-people-01" },
  { stem: "rtp-people4-2", name: "이국적인 모자 청년", faceId: "generated-faceset-missing-people-02" },
  { stem: "rtp-people4-3", name: "머리 장식 이국 여성", faceId: "generated-faceset-missing-people-03" },
  { stem: "rtp-people4-4", name: "대머리 이국 주민", faceId: "generated-faceset-missing-people-04" },
  { stem: "rtp-people4-5", name: "노란 전통옷 남성", faceId: "generated-faceset-missing-people-05" },
  { stem: "rtp-people4-6", name: "터번 노인", faceId: "generated-faceset-missing-party-people-03" },
  { stem: "rtp-people4-7", name: "터번 노파", faceId: "generated-faceset-missing-party-people-04" },
  { stem: "rtp-people5-0", name: "청년 병사", faceId: "generated-faceset-missing-people-06" },
  { stem: "rtp-people5-1", name: "어린 소녀", faceId: "generated-faceset-missing-party-people-05" },
  { stem: "rtp-people5-2", name: "청년 전사", faceId: "generated-faceset-missing-people-07" },
  { stem: "rtp-people5-3", name: "전통 의상 여성", faceId: "generated-faceset-missing-people-08" },
  { stem: "rtp-people5-4", name: "난쟁이 병사", faceId: "generated-faceset-missing-people-09" },
  { stem: "rtp-people5-5", name: "하녀", faceId: "generated-faceset-missing-party-people-06" },
  { stem: "rtp-people5-6", name: "여관 주인", faceId: "generated-faceset-missing-party-people-07" },
  { stem: "rtp-people5-7", name: "노학자", faceId: "generated-faceset-missing-party-people-08" },
  { stem: "sc-legacy1-0", name: "초록 모자 트레이너 소년", faceId: "generated-faceset-missing-scarloxy-00" },
  { stem: "sc-legacy1-1", name: "금발 소년", faceId: "generated-faceset-missing-scarloxy-01" },
  { stem: "sc-legacy1-2", name: "초록 벙거지 소년", faceId: "generated-faceset-missing-scarloxy-02" },
  { stem: "sc-legacy1-3", name: "보라 머리 소녀", faceId: "generated-faceset-missing-scarloxy-03" },
  { stem: "sc-legacy1-4", name: "갈래머리 소녀", faceId: "generated-faceset-missing-scarloxy-04" },
  { stem: "sc-legacy1-5", name: "보라 머리 소년", faceId: "generated-faceset-missing-scarloxy-05" },
  { stem: "sc-legacy1-6", name: "밀짚모자 농부", faceId: "generated-faceset-missing-scarloxy-06" },
  { stem: "sc-legacy1-7", name: "물 도장 보스", faceId: "generated-faceset-missing-scarloxy-07" },
  { stem: "sc-legacy2-0", name: "불 도장 보스", faceId: "generated-faceset-missing-scarloxy-08" },
  { stem: "sc-legacy2-1", name: "풀 도장 보스", faceId: "generated-faceset-missing-scarloxy-09" },
  { stem: "rtp-animal-1", name: "갈색 고양이", faceId: "generated-faceset-missing-people-11" },
  { stem: "mon-m2-4", name: "스톤 골렘", faceId: "easyrpg-faceset-monster-12" },
  { stem: "mon-m2-5", name: "드레이크", faceId: "easyrpg-faceset-monster-13" },
  { stem: "mon-m2-6", name: "악마", faceId: "easyrpg-faceset-monster-14" },
  { stem: "mon-m2-7", name: "마왕", faceId: "easyrpg-faceset-monster-15" },
  { stem: "mon-m3-0", name: "붉은 머리 하피", faceId: "generated-faceset-missing-people-12" },
  { stem: "mon-m3-1", name: "해골 용", faceId: "generated-faceset-missing-party-monster1-00" },
  { stem: "mon-m3-2", name: "검은 두건 괴물", faceId: "generated-faceset-missing-people-14" },
  { stem: "mon-m3-3", name: "보라 갑옷 괴물", faceId: "generated-faceset-missing-people-15" },
  { stem: "mon-m3-4", name: "갈색 원뿔 변신 괴물", faceId: "generated-faceset-missing-party-monster1-01" },
  { stem: "mon-m3-5", name: "붉은 드래곤", faceId: "generated-faceset-missing-monster-01" },
  { stem: "mon-m3-6", name: "붉은 변신 마법사", faceId: "generated-faceset-missing-party-monster1-02" },
  { stem: "mon-m4-1", name: "버섯 요정", faceId: "generated-faceset-missing-party-monster1-05" },
  { stem: "mon-m4-2", name: "갓파", faceId: "generated-faceset-missing-party-monster1-06" },
  { stem: "mon-m4-3", name: "구미호", faceId: "generated-faceset-missing-party-monster1-07" },
  { stem: "mon-m4-4", name: "너구리 둔갑사", faceId: "generated-faceset-missing-party-monster1-08" },
  { stem: "mon-m4-6", name: "얼음 요정", faceId: "generated-faceset-missing-party-monster1-10" },
  { stem: "mon-m5-0", name: "미믹", faceId: "generated-faceset-missing-monster-00" },
  { stem: "mon-m5-1", name: "저주 갑옷", faceId: "generated-faceset-missing-party-monster1-12" },
  { stem: "mon-m5-2", name: "초롱 귀신", faceId: "generated-faceset-missing-party-monster1-13" },
  { stem: "mon-m5-4", name: "마도서 괴물", faceId: "generated-faceset-missing-party-monster1-15" },
  { stem: "mon-m5-5", name: "허수아비 괴물", faceId: "generated-faceset-missing-party-monster2-00" },
  { stem: "mon-m6-0", name: "예티", faceId: "generated-faceset-missing-party-monster2-02" },
  { stem: "mon-m3-7", name: "보라 투구 마족", faceId: "generated-faceset-missing-party-monster1-03" },
  { stem: "mon-m4-0", name: "트렌트", faceId: "generated-faceset-missing-party-monster1-04" },
  { stem: "mon-m4-5", name: "이끼 골렘", faceId: "generated-faceset-missing-party-monster1-09" },
  { stem: "mon-m4-7", name: "만드라고라", faceId: "generated-faceset-missing-party-monster1-11" },
  { stem: "mon-m5-3", name: "저주 인형", faceId: "generated-faceset-missing-party-monster1-14" },
  { stem: "mon-m5-6", name: "태엽 병정", faceId: "generated-faceset-missing-people-13" },
  { stem: "mon-m5-7", name: "촛불 임프", faceId: "generated-faceset-missing-party-monster2-01" },
  { stem: "mon-m6-1", name: "인어 전사", faceId: "generated-faceset-missing-party-monster2-03" },
  { stem: "mon-m6-2", name: "사이클롭스", faceId: "generated-faceset-missing-party-monster2-04" },
  { stem: "mon-m6-3", name: "나방 인간", faceId: "generated-faceset-missing-party-monster2-05" },
  { stem: "mon-m6-4", name: "바실리스크", faceId: "generated-faceset-missing-party-monster2-06" },
  { stem: "mon-m6-5", name: "지니", faceId: "generated-faceset-missing-party-monster2-07" },
  { stem: "mon-m6-6", name: "키메라", faceId: "generated-faceset-missing-party-monster2-08" },
  { stem: "mon-m6-7", name: "타락 천사", faceId: "generated-faceset-missing-party-monster2-09" },
  { stem: "ub-archlich-overlord", name: "리치 대군주", faceId: "generated-faceset-missing-undead-boss1-00" },
  { stem: "ub-bone-dragon", name: "고대 해골 드래곤", faceId: "generated-faceset-missing-undead-boss1-01" },
  { stem: "ub-flesh-abomination", name: "거대 시체 누더기 괴수", faceId: "generated-faceset-missing-undead-boss1-02" },
  { stem: "ub-dread-deathlord", name: "심연 사령 기마왕", faceId: "generated-faceset-missing-undead-boss1-03" },
  { stem: "veh-raft", name: "뗏목", faceId: "generated-faceset-missing-party-vehicles-00" },
  { stem: "veh-boat", name: "배", faceId: "generated-faceset-missing-party-vehicles-01" },
  { stem: "veh-ship", name: "함선", faceId: "generated-faceset-missing-party-vehicles-02" },
  { stem: "veh-balloon", name: "열기구", faceId: "generated-faceset-missing-party-vehicles-03" },
  { stem: "veh-airship", name: "굴착기", faceId: "generated-faceset-missing-party-vehicles-04" },
  { stem: "veh-tank", name: "탱크", faceId: "generated-faceset-missing-party-vehicles-05" },
  { stem: "veh-seaplane", name: "비공정", faceId: "generated-faceset-missing-party-vehicles-06" },
  { stem: "veh-spaceship", name: "우주선", faceId: "generated-faceset-missing-party-vehicles-07" },
  { stem: "ms-boy-01", name: "남학생 1", faceId: "generated-faceset-missing-modern-school1-00" },
  { stem: "ms-boy-02", name: "남학생 2", faceId: "generated-faceset-missing-modern-school1-01" },
  { stem: "ms-boy-03", name: "남학생 3", faceId: "generated-faceset-missing-modern-school1-02" },
  { stem: "ms-boy-04", name: "남학생 4", faceId: "generated-faceset-missing-modern-school1-03" },
  { stem: "ms-boy-05", name: "남학생 5", faceId: "generated-faceset-missing-modern-school1-04" },
  { stem: "ms-boy-06", name: "남학생 6", faceId: "generated-faceset-missing-modern-school1-05" },
  { stem: "ms-boy-07", name: "남학생 7", faceId: "generated-faceset-missing-modern-school1-06" },
  { stem: "ms-boy-08", name: "남학생 8", faceId: "generated-faceset-missing-modern-school1-07" },
  { stem: "ms-boy-09", name: "남학생 9", faceId: "generated-faceset-missing-modern-school1-08" },
  { stem: "ms-boy-10", name: "남학생 10", faceId: "generated-faceset-missing-modern-school1-09" },
  { stem: "ms-girl-01", name: "여학생 1", faceId: "generated-faceset-missing-modern-school1-10" },
  { stem: "ms-girl-02", name: "여학생 2", faceId: "generated-faceset-missing-modern-school1-11" },
  { stem: "ms-girl-03", name: "여학생 3", faceId: "generated-faceset-missing-modern-school1-12" },
  { stem: "ms-girl-04", name: "여학생 4", faceId: "generated-faceset-missing-modern-school1-13" },
  { stem: "ms-girl-05", name: "여학생 5", faceId: "generated-faceset-missing-modern-school1-14" },
  { stem: "ms-girl-06", name: "여학생 6", faceId: "generated-faceset-missing-modern-school1-15" },
  { stem: "ms-girl-07", name: "여학생 7", faceId: "generated-faceset-missing-modern-school2-00" },
  { stem: "ms-girl-08", name: "여학생 8", faceId: "generated-faceset-missing-modern-school2-01" },
  { stem: "ms-girl-09", name: "여학생 9", faceId: "generated-faceset-missing-modern-school2-02" },
  { stem: "ms-girl-10", name: "여학생 10", faceId: "generated-faceset-missing-modern-school2-03" },
  { stem: "ms-club-01", name: "운동부 남학생", faceId: "generated-faceset-missing-modern-school2-04" },
  { stem: "ms-club-02", name: "운동부 여학생", faceId: "generated-faceset-missing-modern-school2-05" },
  { stem: "ms-club-03", name: "미술부 여학생", faceId: "generated-faceset-missing-modern-school2-06" },
  { stem: "ms-club-04", name: "방송·밴드부 남학생", faceId: "generated-faceset-missing-modern-school2-07" },
  { stem: "ms-staff-01", name: "남교사", faceId: "generated-faceset-missing-modern-school2-08" },
  { stem: "ms-staff-02", name: "여교사", faceId: "generated-faceset-missing-modern-school2-09" },
  { stem: "ms-staff-03", name: "체육 교사", faceId: "generated-faceset-missing-modern-school2-10" },
  { stem: "ms-staff-04", name: "보건 교사", faceId: "generated-faceset-missing-modern-school2-11" },
  { stem: "ms-staff-05", name: "교장 선생님", faceId: "generated-faceset-missing-modern-school2-12" },
  { stem: "ms-staff-06", name: "학교 경비원", faceId: "generated-faceset-missing-modern-school2-13" },
  { stem: "ms-staff-07", name: "급식·매점 직원", faceId: "generated-faceset-missing-modern-school2-14" },
  { stem: "ms-staff-08", name: "학생회장", faceId: "generated-faceset-missing-modern-school2-15" },
  { stem: "mc-casual-m01", name: "사복 청년 남 1", faceId: "generated-faceset-missing-modern-city1-00" },
  { stem: "mc-casual-m02", name: "사복 청년 남 2", faceId: "generated-faceset-missing-modern-city1-01" },
  { stem: "mc-casual-m03", name: "사복 청년 남 3", faceId: "generated-faceset-missing-modern-city1-02" },
  { stem: "mc-casual-m04", name: "사복 청년 남 4", faceId: "generated-faceset-missing-modern-city1-03" },
  { stem: "mc-casual-f01", name: "사복 청년 여 1", faceId: "generated-faceset-missing-modern-city1-04" },
  { stem: "mc-casual-f02", name: "사복 청년 여 2", faceId: "generated-faceset-missing-modern-city1-05" },
  { stem: "mc-casual-f03", name: "사복 청년 여 3", faceId: "generated-faceset-missing-modern-city1-06" },
  { stem: "mc-casual-f04", name: "사복 청년 여 4", faceId: "generated-faceset-missing-modern-city1-07" },
  { stem: "mc-casual-m05", name: "사복 청년 남 5", faceId: "generated-faceset-missing-modern-city1-08" },
  { stem: "mc-casual-f05", name: "사복 청년 여 5", faceId: "generated-faceset-missing-modern-city1-09" },
  { stem: "mc-office-m01", name: "직장인 남 1", faceId: "generated-faceset-missing-modern-city1-10" },
  { stem: "mc-office-m02", name: "직장인 남 2", faceId: "generated-faceset-missing-modern-city1-11" },
  { stem: "mc-office-m03", name: "직장인 남 3", faceId: "generated-faceset-missing-modern-city1-12" },
  { stem: "mc-office-m04", name: "직장인 남 4", faceId: "generated-faceset-missing-modern-city1-13" },
  { stem: "mc-office-f01", name: "직장인 여 1", faceId: "generated-faceset-missing-modern-city1-14" },
  { stem: "mc-office-f02", name: "직장인 여 2", faceId: "generated-faceset-missing-modern-city1-15" },
  { stem: "mc-office-f03", name: "직장인 여 3", faceId: "generated-faceset-missing-modern-city2-00" },
  { stem: "mc-office-f04", name: "직장인 여 4", faceId: "generated-faceset-missing-modern-city2-01" },
  { stem: "mc-pub-01", name: "경찰관 (남)", faceId: "generated-faceset-missing-modern-city2-02" },
  { stem: "mc-pub-02", name: "경찰관 (여)", faceId: "generated-faceset-missing-modern-city2-03" },
  { stem: "mc-pub-03", name: "소방관", faceId: "generated-faceset-missing-modern-city2-04" },
  { stem: "mc-pub-04", name: "의사 (남)", faceId: "generated-faceset-missing-modern-city2-05" },
  { stem: "mc-pub-05", name: "간호사 (여)", faceId: "generated-faceset-missing-modern-city2-06" },
  { stem: "mc-pub-06", name: "구급대원", faceId: "generated-faceset-missing-modern-city2-07" },
  { stem: "mc-svc-01", name: "편의점 직원 (남)", faceId: "generated-faceset-missing-modern-city2-08" },
  { stem: "mc-svc-02", name: "편의점 직원 (여)", faceId: "generated-faceset-missing-modern-city2-09" },
  { stem: "mc-svc-03", name: "바리스타", faceId: "generated-faceset-missing-modern-city2-10" },
  { stem: "mc-svc-04", name: "요리사", faceId: "generated-faceset-missing-modern-city2-11" },
  { stem: "mc-svc-05", name: "배달원", faceId: "generated-faceset-missing-modern-city2-12" },
  { stem: "mc-svc-06", name: "정비공", faceId: "generated-faceset-missing-modern-city2-13" },
  { stem: "mc-svc-07", name: "기자·사진사", faceId: "generated-faceset-missing-modern-city2-14" },
  { stem: "mc-svc-08", name: "운전기사", faceId: "generated-faceset-missing-modern-city2-15" },
  { stem: "mc-age-c01", name: "현대 어린이 남 1", faceId: "generated-faceset-missing-modern-city3-00" },
  { stem: "mc-age-c02", name: "현대 어린이 여 1", faceId: "generated-faceset-missing-modern-city3-01" },
  { stem: "mc-age-c03", name: "현대 어린이 남 2", faceId: "generated-faceset-missing-modern-city3-02" },
  { stem: "mc-age-m01", name: "중년 시민 남 1", faceId: "generated-faceset-missing-modern-city3-03" },
  { stem: "mc-age-m02", name: "중년 시민 여 1", faceId: "generated-faceset-missing-modern-city3-04" },
  { stem: "mc-age-m03", name: "중년 상인 여 2", faceId: "generated-faceset-missing-modern-city3-05" },
  { stem: "mc-age-e01", name: "노년 할아버지", faceId: "generated-faceset-missing-modern-city3-06" },
  { stem: "mc-age-e02", name: "노년 할머니", faceId: "generated-faceset-missing-modern-city3-07" },
  { stem: "fc-vil-m01", name: "마을 평민 남 1", faceId: "generated-faceset-missing-fantasy-crowd1-00" },
  { stem: "fc-vil-m02", name: "마을 평민 남 2", faceId: "generated-faceset-missing-fantasy-crowd1-01" },
  { stem: "fc-vil-m03", name: "마을 농부 남 3", faceId: "generated-faceset-missing-fantasy-crowd1-02" },
  { stem: "fc-vil-m04", name: "마을 나무꾼 남 4", faceId: "generated-faceset-missing-fantasy-crowd1-03" },
  { stem: "fc-vil-m05", name: "항구 어부 남 5", faceId: "generated-faceset-missing-fantasy-crowd1-04" },
  { stem: "fc-vil-m06", name: "주점 손님 남 6", faceId: "generated-faceset-missing-fantasy-crowd1-05" },
  { stem: "fc-vil-m07", name: "도시 직인 남 7", faceId: "generated-faceset-missing-fantasy-crowd1-06" },
  { stem: "fc-vil-m08", name: "마을 중년 남 8", faceId: "generated-faceset-missing-fantasy-crowd1-07" },
  { stem: "fc-vil-f01", name: "마을 평민 여 1", faceId: "generated-faceset-missing-fantasy-crowd1-08" },
  { stem: "fc-vil-f02", name: "마을 평민 여 2", faceId: "generated-faceset-missing-fantasy-crowd1-09" },
  { stem: "fc-vil-f03", name: "마을 평민 여 3", faceId: "generated-faceset-missing-fantasy-crowd1-10" },
  { stem: "fc-vil-f04", name: "농가 아가씨 여 4", faceId: "generated-faceset-missing-fantasy-crowd1-11" },
  { stem: "fc-vil-f05", name: "도시 아낙 여 5", faceId: "generated-faceset-missing-fantasy-crowd1-12" },
  { stem: "fc-vil-f06", name: "시녀·하녀 여 6", faceId: "generated-faceset-missing-fantasy-crowd1-13" },
  { stem: "fc-vil-f07", name: "항구 아가씨 여 7", faceId: "generated-faceset-missing-fantasy-crowd1-14" },
  { stem: "fc-vil-f08", name: "마을 중년 여 8", faceId: "generated-faceset-missing-fantasy-crowd1-15" },
  { stem: "fc-grd-01", name: "왕국 경비병 1", faceId: "generated-faceset-missing-fantasy-crowd2-00" },
  { stem: "fc-grd-02", name: "왕국 경비병 2", faceId: "generated-faceset-missing-fantasy-crowd2-01" },
  { stem: "fc-grd-03", name: "왕국 창병 3", faceId: "generated-faceset-missing-fantasy-crowd2-02" },
  { stem: "fc-grd-04", name: "왕국 궁수병 4", faceId: "generated-faceset-missing-fantasy-crowd2-03" },
  { stem: "fc-grd-05", name: "성문 위병 5", faceId: "generated-faceset-missing-fantasy-crowd2-04" },
  { stem: "fc-grd-06", name: "여기사 경비병 6", faceId: "generated-faceset-missing-fantasy-crowd2-05" },
  { stem: "fc-grd-07", name: "경비대장 7", faceId: "generated-faceset-missing-fantasy-crowd2-06" },
  { stem: "fc-grd-08", name: "마을 민병대원 8", faceId: "generated-faceset-missing-fantasy-crowd2-07" },
  { stem: "fc-aca-m01", name: "마법학원 남학생 1", faceId: "generated-faceset-missing-fantasy-crowd2-08" },
  { stem: "fc-aca-m02", name: "마법학원 남학생 2", faceId: "generated-faceset-missing-fantasy-crowd2-09" },
  { stem: "fc-aca-m03", name: "검술학원 남학생 3", faceId: "generated-faceset-missing-fantasy-crowd2-10" },
  { stem: "fc-aca-m04", name: "신전 견습생 남 4", faceId: "generated-faceset-missing-fantasy-crowd2-11" },
  { stem: "fc-aca-f01", name: "마법학원 여학생 1", faceId: "generated-faceset-missing-fantasy-crowd2-12" },
  { stem: "fc-aca-f02", name: "마법학원 여학생 2", faceId: "generated-faceset-missing-fantasy-crowd2-13" },
  { stem: "fc-aca-f03", name: "검술학원 여학생 3", faceId: "generated-faceset-missing-fantasy-crowd2-14" },
  { stem: "fc-aca-f04", name: "치유학원 여학생 4", faceId: "generated-faceset-missing-fantasy-crowd2-15" },
  { stem: "fc-aca-m05", name: "연금학원 남학생 5", faceId: "generated-faceset-missing-fantasy-crowd3-00" },
  { stem: "fc-aca-f05", name: "별점학원 여학생 5", faceId: "generated-faceset-missing-fantasy-crowd3-01" },
  { stem: "fc-kid-m01", name: "마을 소년 1", faceId: "generated-faceset-missing-fantasy-crowd3-02" },
  { stem: "fc-kid-m02", name: "마을 소년 2", faceId: "generated-faceset-missing-fantasy-crowd3-03" },
  { stem: "fc-kid-m03", name: "마을 소년 3", faceId: "generated-faceset-missing-fantasy-crowd3-04" },
  { stem: "fc-kid-f01", name: "마을 소녀 1", faceId: "generated-faceset-missing-fantasy-crowd3-05" },
  { stem: "fc-kid-f02", name: "마을 소녀 2", faceId: "generated-faceset-missing-fantasy-crowd3-06" },
  { stem: "fc-kid-f03", name: "마을 소녀 3", faceId: "generated-faceset-missing-fantasy-crowd3-07" },
  { stem: "fc-eld-m01", name: "촌장 할아버지", faceId: "generated-faceset-missing-fantasy-crowd3-08" },
  { stem: "fc-eld-m02", name: "노인 농부", faceId: "generated-faceset-missing-fantasy-crowd3-09" },
  { stem: "fc-eld-m03", name: "노인 학자", faceId: "generated-faceset-missing-fantasy-crowd3-10" },
  { stem: "fc-eld-f01", name: "마을 할머니 1", faceId: "generated-faceset-missing-fantasy-crowd3-11" },
  { stem: "fc-eld-f02", name: "마을 할머니 2", faceId: "generated-faceset-missing-fantasy-crowd3-12" },
  { stem: "fc-eld-f03", name: "노파 약초사", faceId: "generated-faceset-missing-fantasy-crowd3-13" },
  { stem: "fc-trv-01", name: "여행자 남", faceId: "generated-faceset-missing-fantasy-crowd3-14" },
  { stem: "fc-trv-02", name: "행상인 여", faceId: "generated-faceset-missing-fantasy-crowd3-15" },
  { stem: "tc-east-01", name: "조선 평민 남 1", faceId: "generated-faceset-missing-theme-crowd1-00" },
  { stem: "tc-east-02", name: "조선 평민 남 2", faceId: "generated-faceset-missing-theme-crowd1-01" },
  { stem: "tc-east-03", name: "조선 평민 여 1", faceId: "generated-faceset-missing-theme-crowd1-02" },
  { stem: "tc-east-04", name: "조선 평민 여 2", faceId: "generated-faceset-missing-theme-crowd1-03" },
  { stem: "tc-east-05", name: "서당 학동", faceId: "generated-faceset-missing-theme-crowd1-04" },
  { stem: "tc-east-06", name: "조선 선비", faceId: "generated-faceset-missing-theme-crowd1-05" },
  { stem: "tc-east-07", name: "무협 문하생 남 1", faceId: "generated-faceset-missing-theme-crowd1-06" },
  { stem: "tc-east-08", name: "무협 문하생 여 2", faceId: "generated-faceset-missing-theme-crowd1-07" },
  { stem: "tc-east-09", name: "무협 사형 남 3", faceId: "generated-faceset-missing-theme-crowd1-08" },
  { stem: "tc-east-10", name: "무협 사매 여 4", faceId: "generated-faceset-missing-theme-crowd1-09" },
  { stem: "tc-east-11", name: "조선 포졸 1", faceId: "generated-faceset-missing-theme-crowd1-10" },
  { stem: "tc-east-12", name: "조선 포졸 2", faceId: "generated-faceset-missing-theme-crowd1-11" },
  { stem: "tc-east-13", name: "조선 관군 병사", faceId: "generated-faceset-missing-theme-crowd1-12" },
  { stem: "tc-east-14", name: "조선 무관 장수", faceId: "generated-faceset-missing-theme-crowd1-13" },
  { stem: "tc-east-15", name: "객잔 점소이", faceId: "generated-faceset-missing-theme-crowd1-14" },
  { stem: "tc-east-16", name: "보부상 행상", faceId: "generated-faceset-missing-theme-crowd1-15" },
  { stem: "tc-sf-01", name: "SF 연구원 남 1", faceId: "generated-faceset-missing-theme-crowd2-00" },
  { stem: "tc-sf-02", name: "SF 연구원 여 2", faceId: "generated-faceset-missing-theme-crowd2-01" },
  { stem: "tc-sf-03", name: "SF 수석 과학자", faceId: "generated-faceset-missing-theme-crowd2-02" },
  { stem: "tc-sf-04", name: "SF 엔지니어", faceId: "generated-faceset-missing-theme-crowd2-03" },
  { stem: "tc-sf-05", name: "SF 보안요원 남", faceId: "generated-faceset-missing-theme-crowd2-04" },
  { stem: "tc-sf-06", name: "SF 보안요원 여", faceId: "generated-faceset-missing-theme-crowd2-05" },
  { stem: "tc-sf-07", name: "SF 함교 오퍼레이터", faceId: "generated-faceset-missing-theme-crowd2-06" },
  { stem: "tc-sf-08", name: "SF 메딕", faceId: "generated-faceset-missing-theme-crowd2-07" },
  { stem: "tc-cyb-01", name: "사이버 시민 남 1", faceId: "generated-faceset-missing-theme-crowd2-08" },
  { stem: "tc-cyb-02", name: "사이버 시민 여 2", faceId: "generated-faceset-missing-theme-crowd2-09" },
  { stem: "tc-cyb-03", name: "사이버 해커 남 3", faceId: "generated-faceset-missing-theme-crowd2-10" },
  { stem: "tc-cyb-04", name: "사이버 라이더 여 4", faceId: "generated-faceset-missing-theme-crowd2-11" },
  { stem: "tc-cyb-05", name: "사이버 상인 남 5", faceId: "generated-faceset-missing-theme-crowd2-12" },
  { stem: "tc-cyb-06", name: "사이버 배달원 여 6", faceId: "generated-faceset-missing-theme-crowd2-13" },
  { stem: "tc-cyb-07", name: "사이버 기업원 남 7", faceId: "generated-faceset-missing-theme-crowd2-14" },
  { stem: "tc-cyb-08", name: "사이버 스트리트 키드", faceId: "generated-faceset-missing-theme-crowd2-15" },
  { stem: "fr-adv-01", name: "용사 견습 소년", faceId: "generated-faceset-missing-fantasy-realms1-00" },
  { stem: "fr-adv-02", name: "창공 검사 소녀", faceId: "generated-faceset-missing-fantasy-realms1-01" },
  { stem: "fr-adv-03", name: "대검 중갑 전사", faceId: "generated-faceset-missing-fantasy-realms1-02" },
  { stem: "fr-adv-04", name: "쌍도끼 광전사", faceId: "generated-faceset-missing-fantasy-realms1-03" },
  { stem: "fr-adv-05", name: "백마도사 치유소녀", faceId: "generated-faceset-missing-fantasy-realms1-04" },
  { stem: "fr-adv-06", name: "흑마도사 견습소년", faceId: "generated-faceset-missing-fantasy-realms1-05" },
  { stem: "fr-adv-07", name: "적마도사 귀공사", faceId: "generated-faceset-missing-fantasy-realms1-06" },
  { stem: "fr-adv-08", name: "용기사 창병 남", faceId: "generated-faceset-missing-fantasy-realms1-07" },
  { stem: "fr-adv-09", name: "발키리 창기사 여", faceId: "generated-faceset-missing-fantasy-realms1-08" },
  { stem: "fr-adv-10", name: "시프 도적 소년", faceId: "generated-faceset-missing-fantasy-realms1-09" },
  { stem: "fr-adv-11", name: "여도적 트레저헌터", faceId: "generated-faceset-missing-fantasy-realms1-10" },
  { stem: "fr-adv-12", name: "궁수 레인저 남", faceId: "generated-faceset-missing-fantasy-realms1-11" },
  { stem: "fr-adv-13", name: "사냥꾼 여궁수", faceId: "generated-faceset-missing-fantasy-realms1-12" },
  { stem: "fr-adv-14", name: "격투가 무투소녀", faceId: "generated-faceset-missing-fantasy-realms1-13" },
  { stem: "fr-adv-15", name: "권성 무도가 청년", faceId: "generated-faceset-missing-fantasy-realms1-14" },
  { stem: "fr-adv-16", name: "성기사 팔라딘 남", faceId: "generated-faceset-missing-fantasy-realms1-15" },
  { stem: "fr-adv-17", name: "암흑기사 마검여전사", faceId: "generated-faceset-missing-fantasy-realms2-00" },
  { stem: "fr-adv-18", name: "닌자 시노비 남", faceId: "generated-faceset-missing-fantasy-realms2-01" },
  { stem: "fr-adv-19", name: "쿠노이치 여닌자", faceId: "generated-faceset-missing-fantasy-realms2-02" },
  { stem: "fr-adv-20", name: "사무라이 검사 남", faceId: "generated-faceset-missing-fantasy-realms2-03" },
  { stem: "fr-adv-21", name: "무희 댄서 여", faceId: "generated-faceset-missing-fantasy-realms2-04" },
  { stem: "fr-adv-22", name: "청마도사 마물술사", faceId: "generated-faceset-missing-fantasy-realms2-05" },
  { stem: "fr-adv-23", name: "시간마도사 크로노메이지", faceId: "generated-faceset-missing-fantasy-realms2-06" },
  { stem: "fr-adv-24", name: "기공사 거너 남", faceId: "generated-faceset-missing-fantasy-realms2-07" },
  { stem: "fr-adv-25", name: "연금 약사 여모험가", faceId: "generated-faceset-missing-fantasy-realms2-08" },
  { stem: "fr-kin-01", name: "하이엘프 왕자", faceId: "generated-faceset-missing-fantasy-realms2-09" },
  { stem: "fr-kin-02", name: "하이엘프 공주", faceId: "generated-faceset-missing-fantasy-realms2-10" },
  { stem: "fr-kin-03", name: "다크엘프 여검사", faceId: "generated-faceset-missing-fantasy-realms2-11" },
  { stem: "fr-kin-04", name: "다크엘프 마도사 남", faceId: "generated-faceset-missing-fantasy-realms2-12" },
  { stem: "fr-kin-05", name: "드워프 왕전사", faceId: "generated-faceset-missing-fantasy-realms2-13" },
  { stem: "fr-kin-06", name: "드워프 여전사", faceId: "generated-faceset-missing-fantasy-realms2-14" },
  { stem: "fr-kin-07", name: "드워프 대장장이 노인", faceId: "generated-faceset-missing-fantasy-realms2-15" },
  { stem: "fr-kin-08", name: "고양이수인 여마법사", faceId: "generated-faceset-missing-fantasy-realms3-00" },
  { stem: "fr-kin-09", name: "고양이수인 소년 상인", faceId: "generated-faceset-missing-fantasy-realms3-01" },
  { stem: "fr-kin-10", name: "여우수인 무녀", faceId: "generated-faceset-missing-fantasy-realms3-02" },
  { stem: "fr-kin-11", name: "여우수인 검사 남", faceId: "generated-faceset-missing-fantasy-realms3-03" },
  { stem: "fr-kin-12", name: "늑대수인 전사 여", faceId: "generated-faceset-missing-fantasy-realms3-04" },
  { stem: "fr-kin-13", name: "토끼수인 정찰소녀", faceId: "generated-faceset-missing-fantasy-realms3-05" },
  { stem: "fr-kin-14", name: "곰수인 용병 대장", faceId: "generated-faceset-missing-fantasy-realms3-06" },
  { stem: "fr-kin-15", name: "용인족 여마도사", faceId: "generated-faceset-missing-fantasy-realms3-07" },
  { stem: "fr-kin-16", name: "용인족 성기사 남", faceId: "generated-faceset-missing-fantasy-realms3-08" },
  { stem: "fr-kin-17", name: "천사족 날개 성녀", faceId: "generated-faceset-missing-fantasy-realms3-09" },
  { stem: "fr-kin-18", name: "타천사 흑익 검사", faceId: "generated-faceset-missing-fantasy-realms3-10" },
  { stem: "fr-kin-19", name: "마족 여귀족", faceId: "generated-faceset-missing-fantasy-realms3-11" },
  { stem: "fr-kin-20", name: "마족 장군 남", faceId: "generated-faceset-missing-fantasy-realms3-12" },
  { stem: "fr-kin-21", name: "숲의 요정 페어리", faceId: "generated-faceset-missing-fantasy-realms3-13" },
  { stem: "fr-kin-22", name: "불의 정령술사 아이", faceId: "generated-faceset-missing-fantasy-realms3-14" },
  { stem: "fr-kin-23", name: "물의 운디네 무녀", faceId: "generated-faceset-missing-fantasy-realms3-15" },
  { stem: "fr-kin-24", name: "호빗 하플링 모험가", faceId: "generated-faceset-missing-fantasy-realms4-00" },
  { stem: "fr-kin-25", name: "오크 용병 전사", faceId: "generated-faceset-missing-fantasy-realms4-01" },
  { stem: "fr-emp-01", name: "제국 황제", faceId: "generated-faceset-missing-fantasy-realms4-02" },
  { stem: "fr-emp-02", name: "제국 여황제", faceId: "generated-faceset-missing-fantasy-realms4-03" },
  { stem: "fr-emp-03", name: "제국 흑기사 장군", faceId: "generated-faceset-missing-fantasy-realms4-04" },
  { stem: "fr-emp-04", name: "제국 여장군", faceId: "generated-faceset-missing-fantasy-realms4-05" },
  { stem: "fr-emp-05", name: "제국 참모 군사", faceId: "generated-faceset-missing-fantasy-realms4-06" },
  { stem: "fr-emp-06", name: "제국 정예병", faceId: "generated-faceset-missing-fantasy-realms4-07" },
  { stem: "fr-emp-07", name: "왕국 기사단장", faceId: "generated-faceset-missing-fantasy-realms4-08" },
  { stem: "fr-emp-08", name: "영주 공작 남", faceId: "generated-faceset-missing-fantasy-realms4-09" },
  { stem: "fr-emp-09", name: "영애 귀족 소녀", faceId: "generated-faceset-missing-fantasy-realms4-10" },
  { stem: "fr-emp-10", name: "귀족 도련님 소년", faceId: "generated-faceset-missing-fantasy-realms4-11" },
  { stem: "fr-emp-11", name: "궁정 마법사 남", faceId: "generated-faceset-missing-fantasy-realms4-12" },
  { stem: "fr-emp-12", name: "교황 성하 노인", faceId: "generated-faceset-missing-fantasy-realms4-13" },
  { stem: "fr-emp-13", name: "이단심문관 남", faceId: "generated-faceset-missing-fantasy-realms4-14" },
  { stem: "fr-emp-14", name: "성전사 전투수녀", faceId: "generated-faceset-missing-fantasy-realms4-15" },
  { stem: "fr-emp-15", name: "마왕군 사천왕 화염", faceId: "generated-faceset-missing-fantasy-realms5-00" },
  { stem: "fr-emp-16", name: "마왕군 사천왕 빙결", faceId: "generated-faceset-missing-fantasy-realms5-01" },
  { stem: "fr-emp-17", name: "마왕군 사천왕 암흑", faceId: "generated-faceset-missing-fantasy-realms5-02" },
  { stem: "fr-emp-18", name: "마왕군 사천왕 질풍", faceId: "generated-faceset-missing-fantasy-realms5-03" },
  { stem: "fr-emp-19", name: "암흑 교단 광신도", faceId: "generated-faceset-missing-fantasy-realms5-04" },
  { stem: "fr-emp-20", name: "흑마녀 보스", faceId: "generated-faceset-missing-fantasy-realms5-05" },
  { stem: "fr-emp-21", name: "산적 두목", faceId: "generated-faceset-missing-fantasy-realms5-06" },
  { stem: "fr-emp-22", name: "산적 부하 도적", faceId: "generated-faceset-missing-fantasy-realms5-07" },
  { stem: "fr-emp-23", name: "해적 부선장 여", faceId: "generated-faceset-missing-fantasy-realms5-08" },
  { stem: "fr-emp-24", name: "해적 선원", faceId: "generated-faceset-missing-fantasy-realms5-09" },
  { stem: "fr-emp-25", name: "배신자 암살 간부", faceId: "generated-faceset-missing-fantasy-realms5-10" },
  { stem: "fr-npc-01", name: "무기점 주인", faceId: "generated-faceset-missing-fantasy-realms5-11" },
  { stem: "fr-npc-02", name: "마법상점 노파", faceId: "generated-faceset-missing-fantasy-realms5-12" },
  { stem: "fr-npc-03", name: "여관 주인 아저씨", faceId: "generated-faceset-missing-fantasy-realms5-13" },
  { stem: "fr-npc-04", name: "주점 바텐더 남", faceId: "generated-faceset-missing-fantasy-realms5-14" },
  { stem: "fr-npc-05", name: "도구점 소녀 점원", faceId: "generated-faceset-missing-fantasy-realms5-15" },
  { stem: "fr-npc-06", name: "대장장이 제자 청년", faceId: "generated-faceset-missing-fantasy-realms6-00" },
  { stem: "fr-npc-07", name: "마구간 마부", faceId: "generated-faceset-missing-fantasy-realms6-01" },
  { stem: "fr-npc-08", name: "은행원 금고지기", faceId: "generated-faceset-missing-fantasy-realms6-02" },
  { stem: "fr-npc-09", name: "점쟁이 집시 여인", faceId: "generated-faceset-missing-fantasy-realms6-03" },
  { stem: "fr-npc-10", name: "유랑 서커스 단장", faceId: "generated-faceset-missing-fantasy-realms6-04" },
  { stem: "fr-npc-11", name: "사막 술탄 왕자", faceId: "generated-faceset-missing-fantasy-realms6-05" },
  { stem: "fr-npc-12", name: "사막 무희 공주", faceId: "generated-faceset-missing-fantasy-realms6-06" },
  { stem: "fr-npc-13", name: "사막 도적단원", faceId: "generated-faceset-missing-fantasy-realms6-07" },
  { stem: "fr-npc-14", name: "북방 바이킹 전사", faceId: "generated-faceset-missing-fantasy-realms6-08" },
  { stem: "fr-npc-15", name: "북방 여전사 방패처녀", faceId: "generated-faceset-missing-fantasy-realms6-09" },
  { stem: "fr-npc-16", name: "동방 음양사", faceId: "generated-faceset-missing-fantasy-realms6-10" },
  { stem: "fr-npc-17", name: "동방 무녀 소녀", faceId: "generated-faceset-missing-fantasy-realms6-11" },
  { stem: "fr-npc-18", name: "마도공학 교수 노인", faceId: "generated-faceset-missing-fantasy-realms6-12" },
  { stem: "fr-npc-19", name: "성당 수녀원장", faceId: "generated-faceset-missing-fantasy-realms6-13" },
  { stem: "fr-npc-20", name: "투기장 진행자", faceId: "generated-faceset-missing-fantasy-realms6-14" },
  { stem: "fr-npc-21", name: "항구 선장 노인", faceId: "generated-faceset-missing-fantasy-realms6-15" },
  { stem: "fr-npc-22", name: "약초 채집가 할머니", faceId: "generated-faceset-missing-fantasy-realms7-00" },
  { stem: "fr-npc-23", name: "마법학교 여교수", faceId: "generated-faceset-missing-fantasy-realms7-01" },
  { stem: "fr-npc-24", name: "모험가 길드 신입 남", faceId: "generated-faceset-missing-fantasy-realms7-02" },
  { stem: "fr-npc-25", name: "모험가 길드 신입 여", faceId: "generated-faceset-missing-fantasy-realms7-03" },
];
const pairedCharsetPortraits = PAIRED_CHARSET_PORTRAIT_SETS.flatMap((set) => {
  const setId = `shared-${set.stem}-expressions`;
  return SHARED_PORTRAIT_MODES.map((mode) => ({
    id: sharedPortraitId(setId, mode, "base"),
    name: `${set.name} · ${MODE_LABELS[mode]} ${SHARED_PORTRAIT_EXPRESSION_LABELS.base}`,
    path: `assets/shared/portraits/${set.stem}/${mode}-base.png`,
    setId,
    mode,
    expression: "base" as const,
    rendering: "pixel" as const,
  }));
});
export const SHARED_PORTRAIT_ASSETS: readonly SharedPortraitAsset[] = [
  ...faceSetPortraits,
  ...modernPortraits,
  ...castPortraits,
  ...fantasyPeoplePortraits,
  ...pairedCharsetPortraits,
];

const BY_ID = new Map(SHARED_PORTRAIT_ASSETS.map((asset) => [asset.id, asset]));
const ORIGINAL_FACE_SETS = new Map<string, string>([
  ...expressionSources.map((source): [string, string] => [
    `easyrpg-faceset-${source.baseSheet.toLowerCase()}-${String(source.baseCell).padStart(2, "0")}`,
    `shared-${source.stem}`,
  ]),
  ...FANTASY_PEOPLE_PORTRAIT_SETS.map((set): [string, string] => [
    set.faceId,
    `shared-${set.stem}-expressions`,
  ]),
  ...PAIRED_CHARSET_PORTRAIT_SETS.map((set): [string, string] => [
    set.faceId,
    `shared-${set.stem}-expressions`,
  ]),
  ["generated-faceset-missing-scarloxy-people1-00", "shared-sc-blaze-ace-expressions"],
  ["generated-faceset-missing-scarloxy-people1-01", "shared-sc-flora-botanist-expressions"],
  ["generated-faceset-missing-scarloxy-people1-02", "shared-sc-volt-skater-expressions"],
  ["generated-faceset-missing-scarloxy-people1-03", "shared-sc-nurse-serena-expressions"],
  ["generated-faceset-missing-scarloxy-people1-04", "shared-sc-bug-leo-expressions"],
  ["generated-faceset-missing-scarloxy-people1-05", "shared-sc-prof-cedar-expressions"],
  ["generated-faceset-missing-scarloxy-people1-06", "shared-sc-frost-kimono-expressions"],
  ["generated-faceset-missing-scarloxy-people1-07", "shared-sc-ruin-hiker-expressions"],
  ["generated-faceset-missing-scarloxy-people1-08", "shared-sc-pyro-leader-expressions"],
  ["generated-faceset-missing-scarloxy-people1-09", "shared-sc-aqua-diver-expressions"],
  ["generated-faceset-missing-scarloxy-people1-10", "shared-sc-thunder-dj-expressions"],
  ["generated-faceset-missing-scarloxy-people1-11", "shared-sc-fighting-sensei-expressions"],
  ["generated-faceset-missing-scarloxy-people1-12", "shared-sc-psychic-oracle-expressions"],
  ["generated-faceset-missing-scarloxy-people1-13", "shared-sc-steel-knight-expressions"],
  ["generated-faceset-missing-scarloxy-people1-14", "shared-sc-dragon-tamer-expressions"],
  ["generated-faceset-missing-scarloxy-people1-15", "shared-sc-fairy-idol-expressions"],
  ["generated-faceset-missing-scarloxy-people2-00", "shared-sc-rival-silver-expressions"],
  ["generated-faceset-missing-scarloxy-people2-01", "shared-sc-rival-bianca-expressions"],
  ["generated-faceset-missing-scarloxy-people2-02", "shared-sc-nebula-grunt-m-expressions"],
  ["generated-faceset-missing-scarloxy-people2-03", "shared-sc-nebula-grunt-f-expressions"],
  ["generated-faceset-missing-scarloxy-people2-04", "shared-sc-nebula-admin-expressions"],
  ["generated-faceset-missing-scarloxy-people2-05", "shared-sc-ranger-red-expressions"],
  ["generated-faceset-missing-scarloxy-people2-06", "shared-sc-biker-punk-expressions"],
  ["generated-faceset-missing-scarloxy-people2-07", "shared-sc-hex-medium-expressions"],
  ["generated-faceset-missing-scarloxy-people2-08", "shared-sc-mart-clerk-expressions"],
  ["generated-faceset-missing-scarloxy-people2-09", "shared-sc-breeder-hana-expressions"],
  ["generated-faceset-missing-scarloxy-people2-10", "shared-sc-chef-pierre-expressions"],
  ["generated-faceset-missing-scarloxy-people2-11", "shared-sc-sailor-anchovy-expressions"],
  ["generated-faceset-missing-scarloxy-people2-12", "shared-sc-gentleman-duke-expressions"],
  ["generated-faceset-missing-scarloxy-people2-13", "shared-sc-school-kid-expressions"],
  ["generated-faceset-missing-scarloxy-people2-14", "shared-sc-archaeo-curator-expressions"],
  ["generated-faceset-missing-scarloxy-people2-15", "shared-sc-officer-patrol-expressions"],
]);

const VARIANT_NOTES: Readonly<Record<string, string>> = {
  "shared-green-scholar-expressions": "원본 얼굴의 안경은 파생 초상에 없다.",
  "shared-blue-headband-expressions": "전신에는 검은 모자가 추가되어 있다.",
  "shared-people1-blonde-wave-expressions": "전신에는 토끼 귀 장식이 추가되어 있다.",
  "shared-people1-red-woman-expressions": "초상에는 날개와 광륜이 추가되어 있다.",
  "shared-people1-mint-woman-expressions": "초상에는 요정 날개가 추가되어 있다.",
  "shared-people2-blue-woman-expressions": "초상의 왕관은 원본 얼굴에는 없다.",
  "shared-monster-white-dragon-expressions": "흰 머리·갈기와 청록색 몸을 가진 용이다.",
};

/** Provenance links a family, not identical clothing/body details. */
export function sharedPortraitReferenceNote(setId: string): string {
  return `${VARIANT_NOTES[setId] ?? ""} 원본 얼굴·표정 얼굴·흉상·전신은 별도 그림이다. 복장과 장식을 각각 확인한다.`.trim();
}

export type SharedPortraitStyle = "pixel-hd" | "smooth";

export function findSharedPortrait(resourceId: string | undefined): SharedPortraitAsset | undefined {
  return resourceId === undefined ? undefined : BY_ID.get(resourceId);
}

/** 256px Smooth 동반 파일 경로. 현대 연애 세트처럼 이미 smooth 인 초상은 원래 경로를 그대로 쓴다. */
export function sharedPortraitSmoothPath(asset: SharedPortraitAsset): string {
  return asset.rendering === "smooth"
    ? asset.path
    : asset.path.replace(/^assets\/shared\/portraits\//u, "assets/shared/portraits-smooth/");
}

/** 초상 노드의 `data-portrait-render`. 현대 연애 초상, 프로젝트 화풍이 smooth 인 공용 초상, 256px smooth 생성 흉상은 smooth. */
export function sharedPortraitRendering(
  resourceId: string | undefined,
  portraitStyle?: SharedPortraitStyle,
): SharedPortraitAsset["rendering"] {
  const shared = findSharedPortrait(resourceId);
  if (shared) return portraitStyle === "smooth" ? "smooth" : shared.rendering;
  if (resourceId?.startsWith("appearance-bust-smooth")) return "smooth";
  return "pixel";
}

export function resolveSharedPortraitUrl(resourceId: string, portraitStyle: SharedPortraitStyle = "pixel-hd"): string | null {
  const asset = BY_ID.get(resourceId);
  if (!asset) return null;
  const resolvedPath = portraitStyle === "smooth" ? sharedPortraitSmoothPath(asset) : asset.path;
  return `/${resolvedPath}`;
}

/** 같은 세트·같은 모양의 다른 표정. 공용 초상이 아니거나 그 세트에 그 표정이 없으면 undefined. */
export function sharedPortraitWithExpression(resourceId: string | undefined, expression: SharedPortraitExpression): string | undefined {
  const asset = findSharedPortrait(resourceId);
  const id = asset ? sharedPortraitId(asset.setId, asset.mode, expression) : undefined;
  return id && BY_ID.has(id) ? id : undefined;
}

/** 48px 얼굴 낱장(-00~-15)이 있는 세트인가. 현대 연애 세트는 흉상·전신뿐이다. */
export function sharedPortraitSetHasFaceCells(setId: string): boolean {
  return FACE_EXPRESSION_SETS.some((set) => set.id === setId);
}

const BY_SET_ID = new Map<string, SharedPortraitAsset[]>();
for (const asset of SHARED_PORTRAIT_ASSETS) {
  let list = BY_SET_ID.get(asset.setId);
  if (!list) {
    list = [];
    BY_SET_ID.set(asset.setId, list);
  }
  list.push(asset);
}
const EXPRESSIONS_BY_SET_ID = new Map<string, readonly SharedPortraitExpression[]>();
for (const [setId, list] of BY_SET_ID) {
  const found = new Set(list.map((asset) => asset.expression));
  EXPRESSIONS_BY_SET_ID.set(setId, SHARED_PORTRAIT_EXPRESSIONS.filter((expression) => found.has(expression)));
}

/** 이 세트에 실제로 그려져 있는 표정(공용 76종은 16개, 현대 연애 세트는 5개). */
export function sharedPortraitExpressionsOfSet(setId: string): readonly SharedPortraitExpression[] {
  return EXPRESSIONS_BY_SET_ID.get(setId) ?? [];
}

/** 공용 초상 하나가 참조되면 런타임이 대사 표정으로 바꿔 쓸 수 있는 같은 모양 5장(내보내기용). */
export function sharedPortraitExpressionSiblings(resourceId: string): readonly string[] {
  const asset = findSharedPortrait(resourceId);
  return asset
    ? SHARED_PORTRAIT_DIALOGUE_EXPRESSIONS.map((expression) => sharedPortraitId(asset.setId, asset.mode, expression)).filter((id) => BY_ID.has(id))
    : [];
}

/** 표정 세트 id → 그 세트의 흉상·전신 10장. */
export function sharedPortraitsForSet(setId: string): readonly SharedPortraitAsset[] {
  return BY_SET_ID.get(setId) ?? [];
}

/** 얼굴 낱장 id(shared-<줄기>-expressions-NN) 또는 공용 초상 id → 표정 세트 id. */
export function sharedExpressionSetIdOf(resourceId: string | undefined): string | undefined {
  if (!resourceId) return undefined;
  const portrait = findSharedPortrait(resourceId);
  if (portrait) return portrait.setId;
  const sourceSet = ORIGINAL_FACE_SETS.get(resourceId);
  if (sourceSet) return sourceSet;
  const match = /^(shared-.+-expressions)-\d{2}$/u.exec(resourceId);
  return match && (FACE_EXPRESSION_SETS.some((set) => set.id === match[1]) || MODERN_PORTRAIT_SETS.some((set) => `shared-${set.stem}-expressions` === match[1])) ? match[1] : undefined;
}

/**
 * 대사 한 줄에 실제로 띄울 얼굴. 바탕 얼굴이 공용 초상이면 표정에 맞는 같은 모양 그림으로 바꾼다 —
 * 화자 프로필의 표정 얼굴이 48px 낱장이어도 흉상·전신이 낱장으로 떨어지지 않는다.
 * 프로필 표정 얼굴이 따로 흉상·전신이면 그것이 이긴다.
 */
export function dialogueFaceForEmotion(
  baseResourceId: string | undefined,
  emotion: string | undefined,
  profileFace: string | undefined,
): string | undefined {
  const base = findSharedPortrait(baseResourceId);
  if (!base) return profileFace ?? baseResourceId;
  if (profileFace && /-(?:bust|full)\b|^generated-face-/u.test(profileFace)) return profileFace;
  if (!emotion || !(SHARED_PORTRAIT_DIALOGUE_EXPRESSIONS as readonly string[]).includes(emotion)) return baseResourceId;
  const next = sharedPortraitId(base.setId, base.mode, emotion as SharedPortraitExpression);
  // 표정이 일부만 그려진 세트(현대 연애 5표정 — 분노 없음)는 없는 표정에서 기본 그림에 머문다(깨진 이미지 금지).
  return BY_ID.has(next) ? next : baseResourceId;
}

/**
 * 초상 그림의 원래 시선(화면 기준). 현대 연애 흉상·전신(modern-*)은 모두 화면 오른쪽(→)을 보게 그렸다(2026-10-21 실측, 24종).
 * 대화창은 이 값으로 오른쪽 자리의 초상을 거울로 뒤집어 두 사람이 마주 보게 한다. 모르는 그림은 null(뒤집지 않는다).
 */
export function sharedPortraitNativeGaze(resourceId: string | undefined): "left" | "right" | null {
  if (!resourceId) return null;
  if (/^shared-modern-.+-expressions-(?:bust|full)-[a-z]+$/u.test(resourceId)) return "right";
  return null;
}
