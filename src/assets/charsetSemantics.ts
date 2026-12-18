// EasyRPG RTP 차셋(캐릭터셋) 시맨틱 라벨.
// 시트 배치: 4열×2행 (characterIndex 0~7), 각 캐릭터는 3프레임×4방향.
// 2026-10-05: 모든 번들·공용 원본 칸과 이름/태그를 대조했다.
// 근거: verify-shots/charset-mapping-audit-20261005/SUMMARY.md.
// people1~5/actor1~4/animal/object1~2/vehicles는 각 시트를 characterIndex 셀 단위로 잘라
// (scripts로 4열×2행 그리드 PNG 생성 후 Read 도구로 육안 확인) 라벨링했다.
// appearance 는 아래 방향 정지 프레임을 보고 적은 문장이다 (charsetAppearances.ts).

import { CHARSET_APPEARANCE } from "@/assets/charsetAppearances";
import { sharedCharacterSemantics } from '@/project/sharedCharacters';
import { HEROES_CHARSET_SEMANTICS } from "@/assets/heroesCharsets";
import { FANTASY_PEOPLE_CHARSET_SEMANTICS } from "@/assets/fantasyPeopleCharsets";
import { ASTRA_MASTER_CHARSET_SEMANTICS } from "@/assets/astraMasterCharsets";
import { MODERN_CHARSET_SEMANTICS } from "@/assets/modernCharsets";
import { MODERN_SCHOOL_CHARSET_SEMANTICS } from "@/assets/modernSchoolCharsets";
import { MODERN_CITY_CHARSET_SEMANTICS } from "@/assets/modernCityCharsets";
import { FANTASY_CROWD_CHARSET_SEMANTICS } from "@/assets/fantasyCrowdCharsets";
import { FANTASY_REALMS_CHARSET_SEMANTICS } from "@/assets/fantasyRealmsCharsets";
import { THEME_CROWD_CHARSET_SEMANTICS } from "@/assets/themeCrowdCharsets";
import { SCARLOXY_PEOPLE_CHARSET_SEMANTICS } from "@/assets/scarloxyPeopleCharsets";
import { UNDEAD_CHARSET_SEMANTICS } from "@/assets/undeadCharsets";
import { WIZARDING_CHARSET_SEMANTICS } from "@/assets/wizardingCharsets";
import { JOSEON_CHARSET_SEMANTICS } from "@/assets/joseonCharsets";
import { FALLEN_MIRROR_CHARSET_SEMANTICS } from "@/assets/fallenMirrorCharsets";
import { ACTOR_POSES_CHARSET_SEMANTICS } from "@/assets/actorPosesCharsets";
import type { CharsetLabelOverride } from "@/project/types";

export type CharsetGender = "male" | "female" | "none";
export type CharsetAge = "child" | "youth" | "middle" | "elder";

export interface CharsetSemanticEntry {
  readonly spriteType?: 'bundled' | 'uploaded';
  readonly textureKey: string;
  readonly characterIndex: number;
  readonly label: string;
  readonly gender?: CharsetGender;
  readonly age?: CharsetAge;
  readonly tags: readonly string[];
  readonly appearance?: string;
}

type CharsetSemanticMeta = Pick<CharsetSemanticEntry, "gender" | "age">;
type RawEntry = readonly [index: number, label: string, tags: readonly string[], meta?: CharsetSemanticMeta];

function sheet(textureKey: string, rows: readonly RawEntry[]): CharsetSemanticEntry[] {
  return rows.map(([characterIndex, label, tags, meta]) => ({ textureKey, characterIndex, label, ...meta, tags: [label, ...tags] }));
}

const CHARSET_SEMANTICS_RAW: readonly CharsetSemanticEntry[] = [
  // tex_easyrpg_charset_monster1 — 2026-07-27 사용자 확정: 8칸 전부 채움.
  // 이전에는 0·2·3·4·5 만 있었고 **idx 2 를 "벌"이라 잘못 라벨**했다(실물은 오크).
  // 1·6·7 은 라벨이 없어 "검증되지 않은 칸"이었다 — 그래서 저작이 그 칸을 피하거나
  // 반대로 아무 뜻 없이 골라 썼다.
  { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "슬라임", gender: "none", tags: ["슬라임", "몬스터", "약함", "젤리"] },
  { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 1, label: "붉은 악마", gender: "none", tags: ["악마", "붉은", "몬스터", "뿔"] },
  { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 2, label: "오크", gender: "none", tags: ["오크", "몬스터", "아인", "근접"] },
  { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 3, label: "유령", gender: "none", tags: ["유령", "몬스터", "언데드", "비행"] },
  { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 4, label: "해골", gender: "none", tags: ["해골", "몬스터", "언데드", "스켈레톤"] },
  { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 5, label: "좀비", gender: "none", tags: ["좀비", "몬스터", "언데드"] },
  { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 6, label: "스켈레톤 메이지", gender: "none", tags: ["스켈레톤", "메이지", "언데드", "마법", "몬스터"] },
  { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 7, label: "미노타우르스", gender: "none", tags: ["미노타우르스", "몬스터", "뿔", "거대", "보스"] },
  // tex_easyrpg_charset_monster2 — 2026-07-27 사용자 확정: 8칸 전부 채움.
  // 이전에는 1·4·5 만 있었고 4 를 "모래 골렘", 5 를 "녹룡"이라 했다.
  // **idx 2 는 라벨이 아예 없었는데** 호수 신전의 봉인 3개가 전부 그 칸을 쓰고 있었다.
  { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 0, label: "하피", gender: "none", tags: ["하피", "몬스터", "비행", "날개"] },
  { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 1, label: "청룡", gender: "none", tags: ["청룡", "용", "드래곤", "몬스터"] },
  { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 2, label: "뱀파이어", gender: "none", tags: ["뱀파이어", "몬스터", "언데드", "귀족"] },
  { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 3, label: "마족 장군", gender: "none", tags: ["마족", "장군", "몬스터", "갑옷", "보스"] },
  { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 4, label: "스톤 골렘", gender: "none", tags: ["스톤 골렘", "골렘", "몬스터", "바위"] },
  { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 5, label: "드레이크", gender: "none", tags: ["드레이크", "용", "드래곤", "몬스터"] },
  { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 6, label: "악마", gender: "none", tags: ["악마", "몬스터", "무기", "보스"] },
  { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 7, label: "마왕", gender: "none", tags: ["마왕", "악마", "몬스터", "최종보스", "보스"] },
  // tex_easyrpg_charset_monster3
  // 2026-08-23 픽셀 실측 정정: 0 은 "박쥐형 날짐승"이 아니라 **붉은 머리 하피**다(Monster3.png
  // 프레임 25 = characterIndex 0/down). 이 라벨을 믿고 광산 박쥐 스폰에 쓴 결과 화면에
  // 붉은 머리 사람형이 떴다. monster2#1 역시 박쥐가 아니라 파란 용이다.
  { textureKey: "tex_easyrpg_charset_monster3", characterIndex: 0, label: "붉은 머리 하피", gender: "none", tags: ["하피", "유익 마인", "몬스터", "비행", "날개"] },
  { textureKey: "tex_easyrpg_charset_monster3", characterIndex: 1, label: "해골 용", gender: "none", tags: ["해골", "용", "드래곤", "언데드", "몬스터"] },
  { textureKey: "tex_easyrpg_charset_monster3", characterIndex: 2, label: "검은 두건 괴물", gender: "none", tags: ["두건", "검정", "몬스터"] },
  { textureKey: "tex_easyrpg_charset_monster3", characterIndex: 3, label: "보라 갑옷 괴물", gender: "none", tags: ["보라", "갑옷", "몬스터"] },
  { textureKey: "tex_easyrpg_charset_monster3", characterIndex: 4, label: "갈색 원뿔 변신 괴물", gender: "none", tags: ["갈색", "원뿔", "변신", "몬스터"] },
  { textureKey: "tex_easyrpg_charset_monster3", characterIndex: 5, label: "붉은 드래곤", gender: "none", tags: ["붉은 드래곤", "레드 드래곤", "용", "드래곤", "몬스터", "보스"] },
  { textureKey: "tex_easyrpg_charset_monster3", characterIndex: 6, label: "붉은 변신 마법사", gender: "none", tags: ["붉은", "변신", "마법진", "마법사", "몬스터"] },
  { textureKey: "tex_easyrpg_charset_monster3", characterIndex: 7, label: "보라 투구 마족", gender: "none", tags: ["보라", "투구", "마족", "갑옷", "몬스터"] },

  // 자체 제작 Monster4~6: 생성기의 함수 순서와 실제 12프레임을 함께 대조.
  ...sheet("tex_easyrpg_charset_monster4", [
    [0, "트렌트", ["몬스터", "나무", "수목", "숲", "treant"], { gender: "none" }],
    [1, "버섯 요정", ["몬스터", "버섯", "숲", "mushroom"], { gender: "none" }],
    [2, "갓파", ["몬스터", "요괴", "등딱지", "kappa"], { gender: "none" }],
    [3, "구미호", ["몬스터", "요괴", "여우", "꼬리", "kitsune"], { gender: "none" }],
    [4, "너구리 둔갑사", ["몬스터", "요괴", "너구리", "삿갓", "tanuki"], { gender: "none" }],
    [5, "이끼 골렘", ["몬스터", "골렘", "바위", "이끼", "golem"], { gender: "none" }],
    [6, "얼음 요정", ["몬스터", "요정", "얼음", "날개", "ice sprite"], { gender: "none" }],
    [7, "만드라고라", ["몬스터", "식물", "뿌리", "mandrake"], { gender: "none" }],
  ]),
  ...sheet("tex_easyrpg_charset_monster5", [
    [0, "미믹", ["몬스터", "상자", "이빨", "mimic"], { gender: "none" }],
    [1, "저주 갑옷", ["몬스터", "갑옷", "검", "armor"], { gender: "none" }],
    [2, "초롱 귀신", ["몬스터", "요괴", "초롱", "등불", "lantern"], { gender: "none" }],
    [3, "저주 인형", ["몬스터", "인형", "꼭두각시", "doll"], { gender: "none" }],
    [4, "마도서 괴물", ["몬스터", "책", "이빨", "book"], { gender: "none" }],
    [5, "허수아비 괴물", ["몬스터", "허수아비", "낫", "scarecrow"], { gender: "none" }],
    [6, "태엽 병정", ["몬스터", "병정", "태엽", "clockwork"], { gender: "none" }],
    [7, "촛불 임프", ["몬스터", "초", "촛불", "불꽃", "candle imp"], { gender: "none" }],
  ]),
  ...sheet("tex_easyrpg_charset_monster6", [
    [0, "예티", ["몬스터", "설인", "설원", "yeti"], { gender: "none" }],
    [1, "인어 전사", ["몬스터", "인어", "삼지창", "merfolk"], { gender: "none" }],
    [2, "사이클롭스", ["몬스터", "외눈", "거인", "cyclops"], { gender: "none" }],
    [3, "나방 인간", ["몬스터", "나방", "날개", "mothman"], { gender: "none" }],
    [4, "바실리스크", ["몬스터", "도마뱀", "비늘", "basilisk"], { gender: "none" }],
    [5, "지니", ["몬스터", "정령", "연기", "djinn"], { gender: "none" }],
    [6, "키메라", ["몬스터", "사자", "뱀", "chimera"], { gender: "none" }],
    [7, "타락 천사", ["몬스터", "날개", "검은 날개", "dark angel"], { gender: "none" }],
  ]),
  ...sheet("tex_easyrpg_charset_monster7", [
    [0, "동굴 박쥐", ["몬스터", "박쥐", "흡혈박쥐", "비행", "날개", "bat"], { gender: "none" }],
    [1, "거대 말벌", ["몬스터", "벌", "말벌", "독침", "비행", "hornet", "bee"], { gender: "none" }],
    [2, "과부 거미", ["몬스터", "거미", "독거미", "절지류", "spider"], { gender: "none" }],
    [3, "모래 전갈", ["몬스터", "전갈", "집게", "독침", "사막", "scorpion"], { gender: "none" }],
    [4, "뿔 딱정벌레", ["몬스터", "딱정벌레", "곤충", "뿔", "갑충", "beetle"], { gender: "none" }],
    [5, "칼날 사마귀", ["몬스터", "사마귀", "곤충", "낫", "mantis"], { gender: "none" }],
    [6, "화염 지네", ["몬스터", "지네", "독충", "불", "centipede"], { gender: "none" }],
    [7, "병정 개미", ["몬스터", "개미", "군체", "곤충", "ant"], { gender: "none" }],
  ]),
  ...sheet("tex_easyrpg_charset_monster8", [
    [0, "거대 시궁쥐", ["몬스터", "쥐", "시궁쥐", "하수도", "rat"], { gender: "none" }],
    [1, "바위 대게", ["몬스터", "게", "대게", "해변", "등딱지", "crab"], { gender: "none" }],
    [2, "육상 상어", ["몬스터", "상어", "피라냐", "물고기", "수생", "shark", "piranha"], { gender: "none" }],
    [3, "심해 오징어", ["몬스터", "오징어", "크라켄", "촉수", "바다", "squid"], { gender: "none" }],
    [4, "전기 뱀장어", ["몬스터", "뱀장어", "전기", "번개", "수생", "eel"], { gender: "none" }],
    [5, "부유하는 마검", ["몬스터", "마검", "부유검", "검", "무기", "flying sword"], { gender: "none" }],
    [6, "모래 지렁이", ["몬스터", "지렁이", "샌드웜", "사막", "땅속", "sand worm"], { gender: "none" }],
    [7, "부유하는 눈", ["몬스터", "눈알", "마안", "비홀더", "촉수", "floating eye", "beholder"], { gender: "none" }],
  ]),
  ...sheet("tex_easyrpg_charset_monster9", [
    [0, "해적 선원", ["몬스터", "해적", "선원", "커틀러스", "바다", "pirate", "deckhand"], { gender: "male" }],
    [1, "화승총 해적", ["몬스터", "해적", "화승총", "총잡이", "안대", "pirate", "gunner"], { gender: "male" }],
    [2, "해골 갑판병", ["몬스터", "해골", "해적", "언데드", "갑판병", "corsair", "raider"], { gender: "none" }],
    [3, "빙결 기사", ["몬스터", "기사", "설원", "얼음", "갑옷", "frost knight"], { gender: "none" }],
    [4, "용광로 화염병", ["몬스터", "스팀펑크", "화염병", "방독면", "보일러", "furnace trooper"], { gender: "none" }],
    [5, "청동 기갑병", ["몬스터", "스팀펑크", "오토마톤", "기갑병", "기계", "bronze golem"], { gender: "none" }],
    [6, "사이버 갱", ["몬스터", "사이버펑크", "갱단", "모호크", "바이저", "cyber punk"], { gender: "male" }],
    [7, "경비 사이보그", ["몬스터", "사이버펑크", "사이보그", "경비", "중장갑", "cyber enforcer"], { gender: "none" }],
  ]),
  ...sheet("tex_easyrpg_charset_monster10", [
    [0, "유령 선장", ["몬스터", "유령", "해적", "선장", "보스", "언데드", "ghost captain"], { gender: "none" }],
    [1, "눈보라 늑대", ["몬스터", "늑대", "설원", "얼음", "야수", "blizzard wolf"], { gender: "none" }],
    [2, "서리 정령", ["몬스터", "정령", "얼음", "설원", "빙결", "frost wraith"], { gender: "none" }],
    [3, "혹한 대군주", ["몬스터", "대군주", "설원", "얼음", "보스", "마법사", "winter archon"], { gender: "none" }],
    [4, "증기 드론", ["몬스터", "드론", "스팀펑크", "태엽", "비행", "steam drone"], { gender: "none" }],
    [5, "태엽 거신", ["몬스터", "거신", "스팀펑크", "태엽", "골렘", "보스", "chronos colossus"], { gender: "none" }],
    [6, "사이버 드론", ["몬스터", "드론", "사이버펑크", "해커", "비행", "cyber drone"], { gender: "none" }],
    [7, "오메가 메카", ["몬스터", "메카", "사이버펑크", "로봇", "보스", "omega mech"], { gender: "none" }],
  ]),
  ...sheet("tex_easyrpg_charset_monster11", [
    [0, "황금 스카라베", ["몬스터", "스카라베", "딱정벌레", "사막", "황금", "갑충", "scarab beetle"], { gender: "none" }],
    [1, "아누비스 수호병", ["몬스터", "아누비스", "자칼", "수호병", "사막", "피라미드", "anubis guard"], { gender: "none" }],
    [2, "태양 파라오", ["몬스터", "파라오", "사막", "언데드", "보스", "피라미드", "sun pharaoh"], { gender: "none" }],
    [3, "방사능 전갈", ["몬스터", "전갈", "황무지", "방사능", "독침", "폐허", "rad scorpion"], { gender: "none" }],
    [4, "고철 사냥개", ["몬스터", "사냥개", "황무지", "고철", "돌연변이", "폐허", "scrap hound"], { gender: "none" }],
    [5, "폐허 거수", ["몬스터", "거수", "베히모스", "황무지", "폐허", "보스", "ruin behemoth"], { gender: "none" }],
    [6, "저주받은 마도서", ["몬스터", "마도서", "책", "마법", "부유", "미믹", "cursed grimoire"], { gender: "none" }],
    [7, "마도 키메라", ["몬스터", "키메라", "마법", "사자", "보스", "마수", "elder chimera"], { gender: "none" }],
  ]),
  ...sheet("tex_easyrpg_charset_monster12", [
    [0, "사막 약탈자", ["몬스터", "사막", "약탈자", "터번", "곡도", "도적", "dune raider"], { gender: "male" }],
    [1, "폐허 약탈자", ["몬스터", "황무지", "폐허", "약탈자", "방독면", "고철", "rust marauder"], { gender: "none" }],
    [2, "어둠 마법사", ["몬스터", "마법사", "어둠", "마법학교", "지팡이", "로브", "dark wizard"], { gender: "male" }],
    [3, "룬 갑주병", ["몬스터", "갑주병", "기사", "마법", "갑옷", "성채", "rune warden"], { gender: "none" }],
  ]),

  // tex_easyrpg_charset_people1 — 일반 마을 주민.
  // 2026-07-27 사용자 확정 정정(0~5). 이전 라벨은 0 을 "청년 남성 주민", 4·5 를
  // "거친 남성 주민"·"숄 두른 여성 주민" 이라 했는데 실물은 아이 둘과 흑인 중년 부부다.
  ...sheet("tex_easyrpg_charset_people1", [
    [0, "남자아이", ["아이", "소년", "어린이", "주민"], { gender: "male", age: "child" }],
    [1, "여자아이", ["아이", "소녀", "어린이", "주민"], { gender: "female", age: "child" }],
    [2, "청년 남성", ["주민", "청년", "남성", "모험가"], { gender: "male", age: "youth" }],
    [3, "젊은 여성", ["주민", "여성", "청년"], { gender: "female", age: "youth" }],
    [4, "중년 남성 주민(흑인)", ["주민", "남성", "중년", "흑인"], { gender: "male", age: "middle" }],
    [5, "중년 여성 주민(흑인)", ["주민", "여성", "중년", "흑인"], { gender: "female", age: "middle" }],
    [6, "대머리 남성 주민", ["주민", "남성", "대머리", "중년"], { gender: "male", age: "middle" }],
    [7, "노파", ["노인", "여성", "할머니"], { gender: "female", age: "elder" }],
  ]),
  // tex_easyrpg_charset_people2 — 이색적인 주민/성직자.
  ...sheet("tex_easyrpg_charset_people2", [
    [0, "중절모 신사", ["상인", "신사", "남성", "모자"], { gender: "male" }],
    [1, "수녀", ["노인", "여성", "수녀", "성직자"], { gender: "female", age: "elder" }],
    [2, "승려", ["승려", "남성", "대머리", "성직자"], { gender: "male" }],
    [3, "이국적인 여성", ["여성", "이국적", "댄서"], { gender: "female" }],
    [4, "닌자 소녀", ["아이", "소녀", "닌자"], { gender: "female", age: "child" }],
    [5, "토끼 귀 여성", ["여성", "토끼", "코스튬"], { gender: "female" }],
    [6, "화려한 여왕", ["여왕", "여성", "화려함"], { gender: "female" }],
    [7, "요정 소녀", ["요정", "소녀", "아이", "날개"], { gender: "female", age: "child" }],
  ]),
  // tex_easyrpg_charset_people3 — 왕족과 그 시종.
  // 2026-07-27 사용자 확정 정정(4·5). 이전 라벨은 4 를 "노현자", 5 를 "보라 갑옷 기사"라 했는데
  // 실물은 집사와 여자 메이드다 — 성 안 시종 시트이지 마법사·기사 시트가 아니다.
  ...sheet("tex_easyrpg_charset_people3", [
    [0, "왕", ["왕", "국왕", "남성", "왕관"], { gender: "male" }],
    [1, "여왕", ["여왕", "왕비", "여성", "왕관"], { gender: "female" }],
    [2, "왕자", ["왕자", "남성", "청년"], { gender: "male", age: "youth" }],
    [3, "공주", ["공주", "여성", "청년"], { gender: "female", age: "youth" }],
    [4, "집사", ["집사", "시종", "남성", "정장"], { gender: "male", age: "middle" }],
    [5, "여자 메이드", ["메이드", "시종", "여성", "하녀"], { gender: "female" }],
    [6, "귀족 남성", ["귀족", "남성", "중년"], { gender: "male", age: "middle" }],
    [7, "파란 갑옷 기사", ["기사", "병사", "갑옷", "투구", "뿔투구"]],
  ]),
  // tex_easyrpg_charset_people4 — 이국적인 주민.
  // 2026-07-27 사용자 확정 정정(0~7 전부). 이전 라벨은 0 을 "노년 전사", 5 를 "황금 왕"이라 했는데
  // 실물은 아이 둘로 시작하는 마을 주민 시트다. 사용자가 5·6 을 둘 다 "5번"으로 말했으므로
  // 실제 프레임을 4배로 잘라 육안 확인해 6 을 터번 노인, 7 을 터번 노파로 확정했다.
  ...sheet("tex_easyrpg_charset_people4", [
    [0, "빵모자 아이", ["아이", "어린이", "모자", "주민"], { age: "child" }],
    [1, "삐쭉머리 남자아이", ["아이", "소년", "어린이", "안경"], { gender: "male", age: "child" }],
    [2, "이국적인 모자 청년", ["청년", "남성", "이국적", "모자"], { gender: "male", age: "youth" }],
    [3, "머리 장식 이국 여성", ["여성", "이국적", "머리장식"], { gender: "female" }],
    [4, "대머리 이국 주민", ["주민", "대머리", "이국적", "남성"], { gender: "male" }],
    [5, "노란 전통옷 남성", ["남성", "이국적", "전통옷", "노란색"], { gender: "male" }],
    [6, "터번 노인", ["노인", "이국적", "남성", "터번"], { gender: "male", age: "elder" }],
    [7, "터번 노파", ["노인", "이국적", "여성", "터번"], { gender: "female", age: "elder" }],
  ]),
  // tex_easyrpg_charset_people5 — 여관/마을 NPC.
  ...sheet("tex_easyrpg_charset_people5", [
    [0, "청년 병사", ["병사", "기사", "남성", "청년"], { gender: "male", age: "youth" }],
    [1, "어린 소녀", ["아이", "소녀", "어린이"], { gender: "female", age: "child" }],
    [2, "청년 전사", ["전사", "남성", "청년"], { gender: "male", age: "youth" }],
    [3, "전통 의상 여성", ["여성", "전통의상", "기모노"], { gender: "female" }],
    [4, "난쟁이 병사", ["난쟁이", "병사", "남성"], { gender: "male" }],
    [5, "하녀", ["하녀", "여성", "메이드"], { gender: "female" }],
    [6, "여관 주인", ["여관", "여관주인", "상인", "남성", "중년"], { gender: "male", age: "middle" }],
    [7, "노학자", ["노인", "학자", "남성", "안경"], { gender: "male", age: "elder" }],
  ]),

  // tex_easyrpg_charset_actor1 — 2026-09-04 셀 확대 판독으로 교정: #4 는 갑옷이 아니라 망토 청년 마법사,
  // #5 는 마녀 모자의 젊은 여성 마법사, #7 은 파란 옷·파란 모자의 젊은 여성 마법사다.
  ...sheet("tex_easyrpg_charset_actor1", [
    [0, "청년 용사", ["전사", "용사", "주인공", "남성"], { gender: "male", age: "youth" }],
    [1, "빨간 로브 마법사", ["마법사", "여성", "로브"], { gender: "female" }],
    [2, "붉은 갑옷 기사", ["기사", "전사", "갑옷", "남성"], { gender: "male" }],
    [3, "붉은 갑옷 여전사", ["기사", "전사", "갑옷", "여성"], { gender: "female" }],
    [4, "젊은 남성 마법사", ["마법사", "남성", "청년", "망토"], { gender: "male", age: "youth" }],
    [5, "젊은 여성 마법사", ["마법사", "여성", "청년", "마녀", "모자"], { gender: "female", age: "youth" }],
    [6, "파란 로브 마법사", ["마법사", "남성", "로브", "파란옷"], { gender: "male" }],
    [7, "파란 옷 젊은 여성 마법사", ["마법사", "여성", "청년", "파란옷", "모자"], { gender: "female", age: "youth" }],
  ]),
  // tex_easyrpg_charset_actor2 — #1 은 하늘색 재킷의 젊은 여성,
  // #4 는 붉은 머리띠 중년 전사, #5 는 젊은 여성 도적, #6·#7 은 뾰족 귀 엘프(활 없음)다.
  ...sheet("tex_easyrpg_charset_actor2", [
    [0, "검은 머리 도적", ["도적", "전사", "남성", "흑발"], { gender: "male" }],
    [1, "하늘색 재킷 젊은 여성", ["여성", "청년", "하늘색", "재킷", "주황머리"], { gender: "female", age: "youth" }],
    [2, "녹색 망토 레인저", ["궁수", "레인저", "남성"], { gender: "male" }],
    [3, "녹색 후드 궁수", ["궁수", "레인저", "남성"], { gender: "male" }],
    [4, "갈색 머리 중년 전사", ["전사", "갑옷", "남성", "중년", "갈색머리", "빨간머리띠", "머리띠"], { gender: "male", age: "middle" }],
    [5, "젊은 여성 도적", ["도적", "여성", "청년", "보라머리", "민소매"], { gender: "female", age: "youth" }],
    [6, "젊은 여성 엘프", ["엘프", "여성", "청년", "궁수", "깃털"], { gender: "female", age: "youth" }],
    [7, "젊은 남성 엘프", ["엘프", "남성", "청년", "금발", "궁수", "모자"], { gender: "male", age: "youth" }],
  ]),
  // tex_easyrpg_charset_actor3 — 2026-09-04 셀 확대 판독으로 교정: #2 는 복면 후드 닌자,
  // #3 은 머리 묶음·스카프 여성(노인 사무라이 아님), #6·#7 은 금장식 모자 음유시인(검사·귀족 아님)이다.
  ...sheet("tex_easyrpg_charset_actor3", [
    [0, "사무라이", ["사무라이", "전사", "갑옷", "남성"], { gender: "male" }],
    [1, "동양풍 떠돌이 검객", ["검객", "남성", "동양풍", "떠돌이"], { gender: "male" }],
    [2, "닌자", ["닌자", "남성", "복면", "후드", "가면"], { gender: "male" }],
    [3, "여자 닌자", ["닌자", "여성", "스카프"], { gender: "female" }],
    [4, "빨간 모자 녹색 코트 여인", ["여성", "모자", "빨간모자", "녹색코트", "금발"], { gender: "female" }],
    [5, "무도가", ["무도가", "전사", "남성"], { gender: "male" }],
    [6, "남성 음유시인", ["음유시인", "남성", "금장식", "모자"], { gender: "male" }],
    [7, "여성 음유시인", ["음유시인", "여성", "왕관", "금장식"], { gender: "female" }],
  ]),
  // tex_easyrpg_charset_actor4 — 2026-09-04 셀 확대 판독으로 교정: 사제·가면전사·여전사 없음.
  // #0~#2 는 파란 머리·금발 청년 3인, #3·#4·#6·#7 은 여성 마법사 4인(고깔모자 1), #5 는 금발 남성 갑옷 전사다.
  ...sheet("tex_easyrpg_charset_actor4", [
    [0, "파란 머리 청년", ["청년", "남성", "파란머리"], { gender: "male", age: "youth" }],
    [1, "금발 머리 청년", ["청년", "남성", "금발"], { gender: "male", age: "youth" }],
    [2, "금발 청년2", ["청년", "남성", "금발"], { gender: "male", age: "youth" }],
    [3, "파란 머리 여성 마법사", ["마법사", "여성", "파란머리"], { gender: "female" }],
    [4, "분홍 머리 여성 마법사", ["마법사", "여성", "분홍머리", "노란조끼"], { gender: "female" }],
    [5, "금발 남성 갑옷 전사", ["전사", "갑옷", "남성", "금발"], { gender: "male" }],
    [6, "보라 머리 여성 마법사", ["마법사", "여성", "보라머리"], { gender: "female" }],
    [7, "고깔모자 여성 마법사", ["마법사", "여성", "고깔모자", "마녀", "빨강"], { gender: "female" }],
  ]),

  // tex_easyrpg_charset_animal — 동물.
  ...sheet("tex_easyrpg_charset_animal", [
    [0, "주황 강아지", ["강아지", "개", "코기", "동물"], { gender: "none" }],
    [1, "갈색 고양이", ["고양이", "동물"], { gender: "none" }],
    [2, "닭", ["닭", "동물", "가금류"], { gender: "none" }],
    [3, "양", ["양", "동물"], { gender: "none" }],
    [4, "소", ["소", "동물", "가축"], { gender: "none" }],
    [5, "말", ["말", "동물", "가축"], { gender: "none" }],
    [6, "호랑이", ["호랑이", "동물", "야생"], { gender: "none" }],
    [7, "사자", ["사자", "동물", "야생"], { gender: "none" }],
  ]),
  ...sheet("tex_farming_charset_chicken", [
    [0, "농장 닭", ["닭", "동물", "가금류", "농장", "chicken"], { gender: "none" }],
  ]),
  ...sheet("tex_farming_charset_cow", [
    [0, "농장 젖소", ["소", "젖소", "동물", "가축", "농장", "cow"], { gender: "none" }],
  ]),

  // tex_easyrpg_charset_object1 — 문/상자류.
  ...sheet("tex_easyrpg_charset_object1", [
    [0, "나무 문(패널)", ["문", "나무문", "입구"], { gender: "none" }],
    [1, "나무 문(판자)", ["문", "나무문", "입구"], { gender: "none" }],
    [2, "이중 나무문", ["문", "나무문", "입구"], { gender: "none" }],
    [3, "철문", ["문", "철문", "입구"], { gender: "none" }],
    [4, "철문(단일)", ["문", "철문", "입구"], { gender: "none" }],
    [5, "감옥 문", ["문", "감옥", "철창"], { gender: "none" }],
    [6, "보물 상자", ["보물상자", "상자", "보물"], { gender: "none" }],
    [7, "나무 보물상자", ["나무상자", "보물상자", "상자", "나무"], { gender: "none" }],
  ]),
  // tex_easyrpg_charset_object2 — 기타 사물/기믹. 2026-11-07 원본 화소 재대조: 6번은 회색 바위다(보석·크리스탈이 아니다),
  // 1번은 나무 받침 레버(밧줄 아님), 3번은 누름 버튼 판(받침대 아님), 7번은 광산 수레(서랍장 아님). 레버 두 칸은 아래/위 방향이 당기기 전/후다.
  ...sheet("tex_easyrpg_charset_object2", [
    [0, "돌 받침 레버", ["레버", "스위치", "기믹", "손잡이"], { gender: "none" }],
    [1, "나무 받침 레버", ["레버", "스위치", "기믹", "손잡이"], { gender: "none" }],
    [2, "원형 바닥 판", ["원판", "바닥", "판", "기믹"], { gender: "none" }],
    [3, "누름 버튼 판", ["버튼", "누름판", "스위치", "바닥", "기믹"], { gender: "none" }],
    [4, "바닥 스위치", ["스위치", "기믹", "바닥"], { gender: "none" }],
    [5, "갈색 바위", ["바위", "돌", "장애물", "갈색"], { gender: "none" }],
    [6, "회색 바위", ["바위", "돌", "장애물", "회색"], { gender: "none" }],
    [7, "광산 수레", ["광산 수레", "수레", "광차", "광산", "탄광"], { gender: "none" }],
  ]),

  // tex_easyrpg_charset_vehicles — 탈것.
  ...sheet("tex_easyrpg_charset_vehicles", [
    [0, "뗏목", ["뗏목", "탈것", "배"], { gender: "none" }],
    [1, "배", ["배", "탈것", "보트"], { gender: "none" }],
    [2, "함선", ["함선", "탈것", "배"], { gender: "none" }],
    [3, "열기구", ["열기구", "탈것", "비행"], { gender: "none" }],
    [4, "비행선", ["비행선", "탈것", "비행"], { gender: "none" }],
    [5, "탱크", ["탱크", "탈것"], { gender: "none" }],
    [6, "비행정", ["비행정", "탈것", "비행"], { gender: "none" }],
    [7, "우주선", ["우주선", "탈것", "비행"], { gender: "none" }],
  ]),

  // tex_scarloxy_charset_people1 — Scarloxy MPWSP01 팩 주민 (scripts/import-scarloxy-pack.py 변환,
  // 생성 프리뷰를 Read 도구로 육안 확인해 라벨링).
  ...sheet("tex_scarloxy_charset_people1", [
    [0, "초록 모자 트레이너 소년", ["주인공", "트레이너", "소년", "모자", "배낭", "scarloxy"], { gender: "male", age: "youth" }],
    [1, "금발 소년", ["소년", "금발", "주민", "scarloxy"], { gender: "male", age: "youth" }],
    [2, "초록 벙거지 소년", ["소년", "모자", "벙거지", "주민", "scarloxy"], { gender: "male", age: "youth" }],
    [3, "보라 머리 소녀", ["소녀", "보라 머리", "주민", "scarloxy"], { gender: "female", age: "youth" }],
    [4, "갈래머리 소녀", ["소녀", "아이", "갈래머리", "주민", "scarloxy"], { gender: "female", age: "child" }],
    [5, "보라 머리 소년", ["소년", "청년", "보라머리", "주민", "scarloxy"], { gender: "male", age: "youth" }],
    [6, "밀짚모자 농부", ["농부", "밀짚모자", "주민", "scarloxy"], { gender: "male" }],
    [7, "물 도장 보스", ["보스", "물", "트레이너", "청록 머리", "scarloxy"], { gender: "female" }],
  ]),
  // tex_scarloxy_charset_people2 — Scarloxy MPWSP01 팩 보스 트레이너.
  ...sheet("tex_scarloxy_charset_people2", [
    [0, "불 도장 보스", ["보스", "불", "트레이너", "scarloxy"], { gender: "male" }],
    [1, "풀 도장 보스", ["보스", "풀", "트레이너", "scarloxy"], { gender: "male" }],
  ]),
];

function withAppearance(entry: CharsetSemanticEntry): CharsetSemanticEntry {
  if (entry.appearance) return entry;   // 외형 문장을 명단에 들고 오는 번들(마법 학교 Wizarding*)
  const appearance = CHARSET_APPEARANCE[`${entry.textureKey}#${entry.characterIndex}`];
  if (!appearance) {
    throw new Error(`charset appearance missing: ${entry.textureKey}#${entry.characterIndex}`);
  }
  return { ...entry, appearance };
}

export const CHARSET_SEMANTICS: readonly CharsetSemanticEntry[] = [...CHARSET_SEMANTICS_RAW, ...WIZARDING_CHARSET_SEMANTICS, ...JOSEON_CHARSET_SEMANTICS, ...HEROES_CHARSET_SEMANTICS, ...FANTASY_PEOPLE_CHARSET_SEMANTICS, ...MODERN_CHARSET_SEMANTICS, ...MODERN_SCHOOL_CHARSET_SEMANTICS, ...MODERN_CITY_CHARSET_SEMANTICS, ...FANTASY_CROWD_CHARSET_SEMANTICS, ...FANTASY_REALMS_CHARSET_SEMANTICS, ...THEME_CROWD_CHARSET_SEMANTICS, ...SCARLOXY_PEOPLE_CHARSET_SEMANTICS, ...UNDEAD_CHARSET_SEMANTICS, ...FALLEN_MIRROR_CHARSET_SEMANTICS, ...ACTOR_POSES_CHARSET_SEMANTICS, ...ASTRA_MASTER_CHARSET_SEMANTICS].map(withAppearance);

export function findCharsetSemantic(textureKey: string, characterIndex: number): CharsetSemanticEntry | undefined {
  return [...CHARSET_SEMANTICS, ...sharedCharacterSemantics()].find((entry) => entry.textureKey === textureKey && entry.characterIndex === characterIndex);
}

export function charsetSemanticsForTexture(textureKey: string): readonly CharsetSemanticEntry[] {
  return CHARSET_SEMANTICS.filter((entry) => entry.textureKey === textureKey);
}

export function applyCharsetLabelOverrides(
  base: readonly CharsetSemanticEntry[],
  overrides: readonly CharsetLabelOverride[] | undefined,
): CharsetSemanticEntry[] {
  if (!overrides || overrides.length === 0) return [...base];
  const bySlot = new Map<string, CharsetLabelOverride & { readonly label: string }>();
  for (const override of overrides) {
    const label = override.label.trim();
    if (!label) continue;
    bySlot.set(`${override.textureKey}#${override.characterIndex}`, { ...override, label });
  }
  if (bySlot.size === 0) return [...base];
  const out = base.map((entry) => {
    const key = `${entry.textureKey}#${entry.characterIndex}`;
    const override = bySlot.get(key);
    if (!override) return entry;
    bySlot.delete(key);
    const tags = override.tags && override.tags.length > 0 ? [...override.tags] : entry.tags;
    return { ...entry, label: override.label, tags: [override.label, ...tags.filter((tag) => tag !== override.label)] };
  });
  // 업로드 시트 칸 설명(스토어 팩 캐릭터 등)은 기본 목록에 없으므로 새 항목으로 더한다.
  for (const override of bySlot.values()) {
    if (override.spriteType !== "uploaded") continue;
    const tags = (override.tags ?? []).filter((tag) => tag !== override.label);
    out.push({
      spriteType: "uploaded", textureKey: override.textureKey, characterIndex: override.characterIndex, label: override.label,
      tags: [override.label, ...tags],
      ...(override.gender ? { gender: override.gender } : {}),
      ...(override.age ? { age: override.age } : {}),
      ...(override.appearance ? { appearance: override.appearance } : {}),
    });
  }
  return out;
}

export function upsertCharsetLabelOverride(
  existing: readonly CharsetLabelOverride[] | undefined,
  next: CharsetLabelOverride,
): CharsetLabelOverride[] {
  // 다른 칸의 항목은 그대로 둔다(업로드 시트 설명의 spriteType·외형까지 — 예전엔 이름·태그만 옮겨 스토어 캐릭터 설명이 사라졌다).
  const list: CharsetLabelOverride[] = (existing ?? [])
    .filter((entry) => entry.textureKey !== next.textureKey || entry.characterIndex !== next.characterIndex)
    .map((entry) => ({ ...entry, ...(entry.tags ? { tags: [...entry.tags] } : {}) }));
  const label = next.label.trim();
  if (!label) return list;
  const tags = (next.tags ?? []).map((tag) => tag.trim()).filter((tag) => tag.length > 0);
  list.push({
    textureKey: next.textureKey,
    characterIndex: next.characterIndex,
    label,
    ...(tags.length > 0 ? { tags } : {}),
    origin: next.origin ?? "user",
    ...(next.spriteType ? { spriteType: next.spriteType } : {}),
    ...(next.gender ? { gender: next.gender } : {}),
    ...(next.age ? { age: next.age } : {}),
    ...(next.appearance ? { appearance: next.appearance } : {}),
  });
  return list;
}
