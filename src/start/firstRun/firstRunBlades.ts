// start/firstRun/firstRunBlades.ts
// 첫 사용자 사선 블레이드 5종과 3키워드(무대 · 주인공 · 사건) 자유 조합 풀.
// 원작/외부 게임 이름은 쓰지 않는다. 세 축은 호환 필터 없이 자유롭게 섞인다.
import type { GamePresetId } from "@/project/gameDesignBrief";
import { t } from "@/i18n";

export type FirstRunBladeId = "rpg" | "monster" | "story" | "souls" | "horror";

export type FirstRunBlade = {
  readonly id: FirstRunBladeId;
  readonly presetId: GamePresetId;
  /** 접힌 사선 패널의 짧은 세로 라벨. */
  readonly spine: string;
  /** 키워드 3단어. */
  readonly kicker: string;
  /** 펼친 패널 제목. */
  readonly title: string;
  /** 한 줄 소개. */
  readonly desc: string;
  /** 실제 OPRN 도트 장면 배경 경로. */
  readonly image: string;
  /** 펼친 블레이드 상단에 띄우는 실제 엔진 연출 배지. */
  readonly liveLabel: string;
  /** 2단계 주인공 캐스팅 포드에 세울 기본 도트 주인공 스프라이트 경로. */
  readonly heroSprite: string;
  /** 활성 블레이드 바닥 헤어라인·잠금 강조색. */
  readonly tone: string;
  /** 같은 presetId(예: action-rpg) 안에서 결을 뚜렷이 할 때 덧붙이는 톤 지시. */
  readonly toneDirective?: string;
};

export type BladePlace = {
  readonly label: string;
  readonly tilesetHint: "beodeul_city" | "jp_city" | "wizarding_world" | "joseon_baram";
  /** 2단계 무대 픽커 카드에 표시할 짧은 세계관 분류 배지. */
  readonly worldTag: string;
  /** 2단계 3키워드 시트에서 무대를 고를 때 뒤에 깔리는 실제 OPRN 도트 맵 장면. */
  readonly stageImage: string;
};

export type BladeKeywordRole = "place" | "hero" | "event";
export type BladeMixMode = "genre" | "wild";

export type FirstRunBladeSelection = {
  readonly blade: FirstRunBlade;
  readonly keywords: readonly [string, string, string];
  readonly tilesetHint?: BladePlace["tilesetHint"];
  /** 사용자가 올린 주인공 사진(축소된 data URL). 공방 char-gen(mode: "photo")과 AI 참고 그림으로 전달된다. */
  readonly heroPhoto?: string;
  readonly battleMethod?: "side" | "fieldCommand" | "action";
};

export const FIRST_RUN_BLADES: readonly FirstRunBlade[] = [
  {
    id: "rpg",
    presetId: "adventure-jrpg",
    spine: "왕도 RPG",
    kicker: "파티 · 턴제 · 던전",
    title: "왕도 판타지 RPG",
    desc: "동료와 마을을 떠나 던전 깊은 곳으로 향한다.",
    image: "/assets/start/blades/bg-rpg.png",
    liveLabel: "턴제 파티 전투",
    heroSprite: "/assets/start/blades/rpg-hero.png",
    tone: "#93c5fd",
  },
  {
    id: "monster",
    presetId: "monster-collect",
    spine: "몬스터 수집",
    kicker: "파트너 · 조우 · 포획",
    title: "몬스터 수집 모험",
    desc: "첫 파트너와 풀숲에서 새로운 동료를 만난다.",
    image: "/assets/start/blades/bg-monster.png",
    liveLabel: "1:1 파트너 배틀",
    heroSprite: "/assets/start/blades/monster-trainer.png",
    tone: "#6ee7b7",
  },
  {
    id: "story",
    presetId: "story-cutscene",
    spine: "기억 스토리",
    kicker: "전투 없음 · 컷신 · 여운",
    title: "기억을 걷는 스토리",
    desc: "대사와 음악, 컷신 호흡으로 오래 남는 이야기를 쓴다.",
    image: "/assets/start/blades/bg-story.png",
    liveLabel: "대화 · 컷신 연출",
    heroSprite: "/assets/start/blades/story-left.png",
    tone: "#d8b4fe",
  },
  {
    id: "souls",
    presetId: "action-rpg",
    spine: "고난이도 액션",
    kicker: "회피 · 패링 · 보스전",
    title: "고난이도 액션 RPG",
    desc: "화톳불에서 다시 일어나 거대 보스의 패턴을 돌파한다.",
    image: "/assets/start/blades/bg-souls.png",
    liveLabel: "실시간 보스 액션",
    heroSprite: "/assets/start/blades/souls-knight-ready.png",
    tone: "#fdba74",
    toneDirective: "화톳불·체크포인트에서 거듭 도전하며 회피와 패링으로 거대 보스의 패턴을 파훼하는 고난이도 2D 실시간 액션 RPG.",
  },
  {
    id: "horror",
    presetId: "school-horror",
    spine: "심야 공포",
    kicker: "손전등 · 숨기 · 탈출",
    title: "심야 추격 호러",
    desc: "어두운 복도에서 다가오는 존재를 피해 탈출한다.",
    image: "/assets/start/blades/bg-horror.png",
    liveLabel: "손전등 · 추격 공포",
    heroSprite: "/assets/start/blades/horror-survivor.png",
    tone: "#fda4af",
  },
] as const;

export const BLADE_SLOT_ROLES: readonly { readonly id: BladeKeywordRole; readonly label: string }[] = [
  { id: "place", label: "무대" },
  { id: "hero", label: "주인공" },
  { id: "event", label: "사건" },
] as const;

/** 공용 무대 풀 — 26개 모두 실제 보유 칩셋 4종과 고유한 OPRN 탑뷰 도트 맵 장면에 대응한다. */
export const BLADE_PLACES: readonly BladePlace[] = [
  { label: "안개 낀 항구 마을", tilesetHint: "beodeul_city", worldTag: "판타지", stageImage: "/assets/start/stages/harbor-village.png" },
  { label: "폭풍 치는 등대 섬", tilesetHint: "beodeul_city", worldTag: "판타지", stageImage: "/assets/start/stages/storm-lighthouse.png" },
  { label: "비밀이 숨은 부두 창고", tilesetHint: "jp_city", worldTag: "현대", stageImage: "/assets/start/stages/harbor-warehouse.png" },
  { label: "불 꺼진 심야 폐교", tilesetHint: "jp_city", worldTag: "현대", stageImage: "/assets/start/stages/midnight-school.png" },
  { label: "막차가 끊긴 지하철역", tilesetHint: "jp_city", worldTag: "현대", stageImage: "/assets/start/stages/subway-platform.png" },
  { label: "골목 끝 심야 편의점", tilesetHint: "jp_city", worldTag: "현대", stageImage: "/assets/start/stages/midnight-konbini.png" },
  { label: "촛불 켜진 마법학교 연회장", tilesetHint: "wizarding_world", worldTag: "마법학교", stageImage: "/assets/start/stages/wz-common.png" },
  { label: "금지된 고성 지하 서고", tilesetHint: "wizarding_world", worldTag: "마법학교", stageImage: "/assets/start/stages/wz-library.png" },
  { label: "심연의 마왕성 보스 홀", tilesetHint: "beodeul_city", worldTag: "던전", stageImage: "/assets/start/stages/abyss-boss-hall.png" },
  { label: "물레방아 도는 조선 마을", tilesetHint: "joseon_baram", worldTag: "조선", stageImage: "/assets/start/stages/joseon-town.png" },
  { label: "도깨비불 낀 폐궁", tilesetHint: "joseon_baram", worldTag: "조선", stageImage: "/assets/start/stages/ghost-palace.png" },
  { label: "국경 고갯길 객잔", tilesetHint: "joseon_baram", worldTag: "조선", stageImage: "/assets/start/stages/joseon-inn.png" },
  { label: "햇살 가득한 파트너 마을", tilesetHint: "beodeul_city", worldTag: "몬스터", stageImage: "/assets/emerald-monster/opening/town.png" },
  { label: "야생 풀숲 1번 도로", tilesetHint: "beodeul_city", worldTag: "몬스터", stageImage: "/assets/emerald-monster/opening/route.png" },
  { label: "첫 파트너 연구소", tilesetHint: "beodeul_city", worldTag: "몬스터", stageImage: "/assets/emerald-monster/opening/lab.png" },
  { label: "풀잎 체육관 아레나", tilesetHint: "beodeul_city", worldTag: "몬스터", stageImage: "/assets/emerald-monster/opening/gym.png" },
  { label: "야근 불 꺼진 오피스", tilesetHint: "jp_city", worldTag: "현대", stageImage: "/assets/start/stages/night-office.png" },
  { label: "노을 지는 회사 옥상", tilesetHint: "jp_city", worldTag: "현대", stageImage: "/assets/start/stages/sunset-rooftop.png" },
  { label: "분수대가 있는 도시 공원", tilesetHint: "jp_city", worldTag: "현대", stageImage: "/assets/start/stages/city-park-fountain.png" },
  { label: "방과 후 학교 운동장", tilesetHint: "jp_city", worldTag: "현대", stageImage: "/assets/start/stages/jp-school.png" },
  { label: "전차가 지나는 역 앞 거리", tilesetHint: "jp_city", worldTag: "현대", stageImage: "/assets/start/stages/jp-tram.png" },
  { label: "바람 부는 조선 들판", tilesetHint: "joseon_baram", worldTag: "조선", stageImage: "/assets/start/stages/joseon-field.png" },
  { label: "용암이 흐르는 화산 신전", tilesetHint: "beodeul_city", worldTag: "판타지", stageImage: "/assets/start/stages/volcano-temple.png" },
  { label: "잿더미가 된 폐허 마을", tilesetHint: "beodeul_city", worldTag: "다크 판타지", stageImage: "/assets/start/stages/ruined-village.png" },
  { label: "얼어붙은 빙하 계곡", tilesetHint: "beodeul_city", worldTag: "판타지", stageImage: "/assets/start/stages/ice-valley.png" },
  { label: "횃불이 타는 지하 동굴", tilesetHint: "beodeul_city", worldTag: "던전", stageImage: "/assets/start/stages/dungeon-cave.png" },
] as const;

/** 공용 주인공 풀 — 「엉뚱하게 섞기」에서 장르와 무관하게 자유 조합된다. */
export const BLADE_HEROES: readonly string[] = [
  "은퇴한 전설의 용사",
  "낙제 위기 견습 마법사",
  "기억을 잃은 여행자",
  "심야 편의점 알바생",
  "비밀을 숨긴 전학생",
  "몰락한 가문의 막내",
  "떠돌이 도사와 제자",
  "말단 야간 경비원",
  "고장 난 기계 소녀",
  "허당 신참 탐정",
  "시간을 되감는 우체부",
  "겁 많은 초보 모험가",
  "왕실을 떠난 호위 무사",
  "마왕성에서 해고된 비서",
  "말하는 검은 고양이",
  "졸업을 앞둔 연금술사",
] as const;

/** 공용 사건 풀 — 「엉뚱하게 섞기」에서 장르와 무관하게 자유 조합된다. */
export const BLADE_EVENTS: readonly string[] = [
  "사라진 등대지기 구출",
  "봉인된 고대 유적 개방",
  "10년 늦게 도착한 편지",
  "뒤에서 가까워지는 발소리",
  "한 방이 치명적인 수호자",
  "희귀 아기 정령과의 조우",
  "자정에 모든 문이 잠긴 밤",
  "배신한 옛 스승과의 결투",
  "첫 체육관 배지 도전",
  "그날 밤 말하지 못한 진심",
  "가짜 영웅 사칭단 소탕",
  "화톳불이 꺼진 붉은 달",
  "거울 속에만 비치는 그림자",
  "전설의 알 부화 작전",
  "멈춰 버린 시계탑의 하루",
  "비상 열쇠 3개를 찾아 탈출",
  "왕실 보물 도난 사건",
  "최약체 파트너의 대반전",
  "꺼져 가는 손전등 배터리",
  "사라진 친구의 마지막 메모",
] as const;

export const BLADE_KEYWORD_POOLS: readonly (readonly string[])[] = [
  BLADE_PLACES.map((place) => place.label),
  BLADE_HEROES,
  BLADE_EVENTS,
] as const;

/** 장르별 맞춤 조합 풀 — 첫 진입과 「장르 안에서 섞기」에서 맥락이 맞는 조합만 고른다. */
export const BLADE_GENRE_POOLS: Readonly<Record<FirstRunBladeId, readonly [readonly string[], readonly string[], readonly string[]]>> = {
  rpg: [
    ["심연의 마왕성 보스 홀", "횃불이 타는 지하 동굴", "안개 낀 항구 마을", "촛불 켜진 마법학교 연회장", "얼어붙은 빙하 계곡", "물레방아 도는 조선 마을"],
    ["은퇴한 전설의 용사", "낙제 위기 견습 마법사", "기억을 잃은 여행자", "몰락한 가문의 막내", "왕실을 떠난 호위 무사", "마왕성에서 해고된 비서", "졸업을 앞둔 연금술사"],
    ["봉인된 고대 유적 개방", "사라진 등대지기 구출", "가짜 영웅 사칭단 소탕", "왕실 보물 도난 사건", "배신한 옛 스승과의 결투"],
  ],
  monster: [
    ["햇살 가득한 파트너 마을", "야생 풀숲 1번 도로", "첫 파트너 연구소", "풀잎 체육관 아레나", "안개 낀 항구 마을", "분수대가 있는 도시 공원"],
    ["겁 많은 초보 모험가", "낙제 위기 견습 마법사", "말하는 검은 고양이", "졸업을 앞둔 연금술사", "비밀을 숨긴 전학생"],
    ["희귀 아기 정령과의 조우", "첫 체육관 배지 도전", "전설의 알 부화 작전", "최약체 파트너의 대반전", "사라진 등대지기 구출"],
  ],
  story: [
    ["노을 지는 회사 옥상", "야근 불 꺼진 오피스", "분수대가 있는 도시 공원", "전차가 지나는 역 앞 거리", "물레방아 도는 조선 마을", "방과 후 학교 운동장"],
    ["기억을 잃은 여행자", "심야 편의점 알바생", "비밀을 숨긴 전학생", "고장 난 기계 소녀", "시간을 되감는 우체부", "허당 신참 탐정"],
    ["10년 늦게 도착한 편지", "그날 밤 말하지 못한 진심", "멈춰 버린 시계탑의 하루", "사라진 친구의 마지막 메모", "사라진 등대지기 구출"],
  ],
  souls: [
    ["용암이 흐르는 화산 신전", "잿더미가 된 폐허 마을", "도깨비불 낀 폐궁", "횃불이 타는 지하 동굴", "폭풍 치는 등대 섬", "금지된 고성 지하 서고"],
    ["은퇴한 전설의 용사", "왕실을 떠난 호위 무사", "몰락한 가문의 막내", "떠돌이 도사와 제자", "고장 난 기계 소녀"],
    ["한 방이 치명적인 수호자", "배신한 옛 스승과의 결투", "화톳불이 꺼진 붉은 달", "봉인된 고대 유적 개방", "자정에 모든 문이 잠긴 밤"],
  ],
  horror: [
    ["불 꺼진 심야 폐교", "막차가 끊긴 지하철역", "골목 끝 심야 편의점", "야근 불 꺼진 오피스", "비밀이 숨은 부두 창고", "도깨비불 낀 폐궁"],
    ["심야 편의점 알바생", "비밀을 숨긴 전학생", "말단 야간 경비원", "허당 신참 탐정", "겁 많은 초보 모험가"],
    ["뒤에서 가까워지는 발소리", "자정에 모든 문이 잠긴 밤", "거울 속에만 비치는 그림자", "비상 열쇠 3개를 찾아 탈출", "꺼져 가는 손전등 배터리", "사라진 친구의 마지막 메모"],
  ],
};

export function getGenrePlaces(bladeId: FirstRunBladeId): readonly BladePlace[] {
  const labels = new Set(BLADE_GENRE_POOLS[bladeId][0]);
  return BLADE_PLACES.filter((place) => labels.has(place.label));
}

export function getBladeSlotPool(bladeId: FirstRunBladeId, slotIndex: 0 | 1 | 2, mode: BladeMixMode): readonly string[] {
  return mode === "genre" ? BLADE_GENRE_POOLS[bladeId][slotIndex] : BLADE_KEYWORD_POOLS[slotIndex]!;
}

export function pickRandomKeyword(pool: readonly string[], exclude?: string, random: () => number = Math.random): string {
  if (pool.length === 0) return "";
  if (pool.length === 1) return pool[0]!;
  const index = Math.floor(Math.max(0, Math.min(0.999999, random())) * pool.length);
  const picked = pool[index]!;
  if (picked !== exclude) return picked;
  return pool[(index + 1) % pool.length]!;
}

export function rollKeywordSlots(
  current: readonly [string, string, string],
  locks: readonly [boolean, boolean, boolean],
  random: () => number = Math.random,
): [string, string, string] {
  return [
    locks[0] ? current[0] : pickRandomKeyword(BLADE_KEYWORD_POOLS[0]!, current[0], random),
    locks[1] ? current[1] : pickRandomKeyword(BLADE_KEYWORD_POOLS[1]!, current[1], random),
    locks[2] ? current[2] : pickRandomKeyword(BLADE_KEYWORD_POOLS[2]!, current[2], random),
  ];
}

export function rollGenreKeywordSlots(
  bladeId: FirstRunBladeId,
  current: readonly [string, string, string],
  locks: readonly [boolean, boolean, boolean],
  random: () => number = Math.random,
): [string, string, string] {
  const pools = BLADE_GENRE_POOLS[bladeId];
  return [
    locks[0] ? current[0] : pickRandomKeyword(pools[0], current[0], random),
    locks[1] ? current[1] : pickRandomKeyword(pools[1], current[1], random),
    locks[2] ? current[2] : pickRandomKeyword(pools[2], current[2], random),
  ];
}

export function findPlaceTilesetHint(placeText: string): BladePlace["tilesetHint"] | undefined {
  const trimmed = placeText.trim();
  return BLADE_PLACES.find((place) => place.label === trimmed || t(place.label) === trimmed)?.tilesetHint;
}

export function findPlaceStageImage(placeText: string): string | undefined {
  const trimmed = placeText.trim();
  return BLADE_PLACES.find((place) => place.label === trimmed || t(place.label) === trimmed)?.stageImage;
}

export function composeBladeSentence(blade: FirstRunBlade, keywords: readonly [string, string, string]): string {
  const parts = keywords.map((item) => item.trim()).filter(Boolean);
  if (parts.length === 0) return blade.title;
  return `${parts.join(" · ")} — ${blade.title}`;
}
