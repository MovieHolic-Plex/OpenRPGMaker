// char-gen-v2 포즈 파이프라인(Carbon High) 정본 40시트 320슬롯 만석 (Actor1:0~7 × 5시트[일상·생활·전투·탐험·드라마] · ActorPoses1~40). RM2K3 CharSet 규격 288×256.
// 정본 원본·굽기: /home/main/char-gen-v2/catalog/actor-poses/ (`char-gen-v2 install-poses --oprn <루트> [--check]`).
// - 홀수 시트 (ActorPoses1·3·5·7·9·11·13·15, 슬롯 0~7): 수면 · 의자앉기 · 컷신감정4종 · 부상무릎꿇기 · 사다리 · 수영 · 채집 · 팔짱/독서
// - 짝수 시트 (ActorPoses2·4·6·8·10·12·14·16, 슬롯 0~7): 낚시 · 채광 · 벌목 · 농사(호미/물주기) · 요리/망치질 · 들기운반 · 밀기 · 춤/류트
// - 확장 시트 (ActorPoses17~40, 각 인물당 3시트 × 슬롯 0~7): 트랙 A 액션전투 · 트랙 B 탐험/잠입/기믹 · 트랙 C 드라마/감정/연애
// 가로·와이드 특수 포즈(side/sprawl/ko_flat 32×24 · slash_wide/thrust_wide 36×32) 및 전체 투명 GIF는 public/assets/generated/actor-poses/ 에 함께 설치된다.
import type { CharsetAge, CharsetGender, CharsetSemanticEntry } from "@/assets/charsetSemantics";
import type { EasyRpgCharsetAsset } from "@/assets/easyrpgRtp";

export const ACTOR_POSES_TEXTURE = "tex_oprn_charset_actor_poses1";
export const ACTOR_POSES2_TEXTURE = "tex_oprn_charset_actor_poses2";
export const ACTOR_POSES17_TEXTURE = "tex_oprn_charset_actor_poses17";
export const ACTOR_POSES18_TEXTURE = "tex_oprn_charset_actor_poses18";
export const ACTOR_POSES19_TEXTURE = "tex_oprn_charset_actor_poses19";

type ActorPoseKind = "daily" | "minigame" | "combat" | "explore" | "drama";

interface ActorPoseProfile {
  readonly actorIndex: number;
  readonly dailySheetNum: number;
  readonly minigameSheetNum: number;
  readonly combatSheetNum?: number;
  readonly exploreSheetNum?: number;
  readonly dramaSheetNum?: number;
  readonly shortName: string;
  readonly sourceTag: string;
  readonly gender: CharsetGender;
  readonly age?: CharsetAge;
  readonly summary: string;
  readonly charTags: readonly string[];
}

const ACTOR1_POSE_PROFILES: readonly ActorPoseProfile[] = [
  {
    actorIndex: 0,
    dailySheetNum: 1,
    minigameSheetNum: 2,
    combatSheetNum: 17,
    exploreSheetNum: 18,
    dramaSheetNum: 19,
    shortName: "주인공",
    sourceTag: "Actor1",
    gender: "male",
    age: "youth",
    summary: "갈색 머리와 은색 머리띠·파란 튜닉의 주인공(Actor1:0)",
    charTags: ["주인공", "청년용사", "용사", "남성", "Actor1", "Actor1:0"],
  },
  {
    actorIndex: 1,
    dailySheetNum: 3,
    minigameSheetNum: 4,
    combatSheetNum: 20,
    exploreSheetNum: 21,
    dramaSheetNum: 22,
    shortName: "빨간 로브 마법사",
    sourceTag: "Actor1:1",
    gender: "female",
    age: "youth",
    summary: "긴 파란 머리와 흰 깃·빨간 로브의 히로인 마법사(Actor1:1)",
    charTags: ["히로인", "빨간로브", "파란머리", "마법사", "여성", "Actor1", "Actor1:1"],
  },
  {
    actorIndex: 2,
    dailySheetNum: 5,
    minigameSheetNum: 6,
    combatSheetNum: 23,
    exploreSheetNum: 24,
    dramaSheetNum: 25,
    shortName: "붉은 갑옷 기사",
    sourceTag: "Actor1:2",
    gender: "male",
    summary: "흰 날개 뿔 붉은 투구와 붉은 갑옷·은빛 바이저의 기사(Actor1:2)",
    charTags: ["기사", "전사", "붉은갑옷", "투구", "남성", "Actor1", "Actor1:2"],
  },
  {
    actorIndex: 3,
    dailySheetNum: 7,
    minigameSheetNum: 8,
    combatSheetNum: 26,
    exploreSheetNum: 27,
    dramaSheetNum: 28,
    shortName: "붉은 갑옷 여전사",
    sourceTag: "Actor1:3",
    gender: "female",
    summary: "작은 날개 붉은 투구와 풍성한 금갈색 머리·붉은 갑옷의 여전사(Actor1:3)",
    charTags: ["여전사", "여기사", "기사", "붉은갑옷", "여성", "Actor1", "Actor1:3"],
  },
  {
    actorIndex: 4,
    dailySheetNum: 9,
    minigameSheetNum: 10,
    combatSheetNum: 29,
    exploreSheetNum: 30,
    dramaSheetNum: 31,
    shortName: "젊은 남성 마법사",
    sourceTag: "Actor1:4",
    gender: "male",
    age: "youth",
    summary: "넓은 검은 광대모자와 파란 망토·붉은 장갑의 젊은 남성 마법사(Actor1:4)",
    charTags: ["마법사", "광대모자", "파란망토", "청년", "남성", "Actor1", "Actor1:4"],
  },
  {
    actorIndex: 5,
    dailySheetNum: 11,
    minigameSheetNum: 12,
    combatSheetNum: 32,
    exploreSheetNum: 33,
    dramaSheetNum: 34,
    shortName: "젊은 여성 마법사",
    sourceTag: "Actor1:5",
    gender: "female",
    age: "youth",
    summary: "검은 뾰족 마녀 모자와 보라 머리·검정/파랑 드레스의 여성 마법사(Actor1:5)",
    charTags: ["마녀", "마법사", "마녀모자", "보라머리", "여성", "Actor1", "Actor1:5"],
  },
  {
    actorIndex: 6,
    dailySheetNum: 13,
    minigameSheetNum: 14,
    combatSheetNum: 35,
    exploreSheetNum: 36,
    dramaSheetNum: 37,
    shortName: "파란 로브 마법사",
    sourceTag: "Actor1:6",
    gender: "male",
    summary: "검은 단발과 은색 이마띠·황금장식 파란 로브의 남성 마법사(Actor1:6)",
    charTags: ["마법사", "파란로브", "흑발", "검은 머리", "남성", "Actor1", "Actor1:6"],
  },
  {
    actorIndex: 7,
    dailySheetNum: 15,
    minigameSheetNum: 16,
    combatSheetNum: 38,
    exploreSheetNum: 39,
    dramaSheetNum: 40,
    shortName: "파란 모자 여성 마법사",
    sourceTag: "Actor1:7",
    gender: "female",
    age: "youth",
    summary: "주황 띠 파란 챙모자와 검은 긴 머리·황금장식 파란 로브의 여성 마법사(Actor1:7)",
    charTags: ["마법사", "파란모자", "파란로브", "흑발", "검은 머리", "여성", "Actor1", "Actor1:7"],
  },
];

export interface Actor1AutoPoseSheetKeys {
  readonly dailyTextureKey: string;
  readonly minigameTextureKey: string;
  readonly combatTextureKey: string;
  readonly exploreTextureKey: string;
  readonly dramaTextureKey: string;
}

export function actor1PoseSheetsForIndex(actorIndex: number): Actor1AutoPoseSheetKeys | null {
  const profile = ACTOR1_POSE_PROFILES.find((entry) => entry.actorIndex === actorIndex);
  if (!profile || profile.combatSheetNum === undefined || profile.exploreSheetNum === undefined || profile.dramaSheetNum === undefined) {
    return null;
  }
  return {
    dailyTextureKey: `tex_oprn_charset_actor_poses${profile.dailySheetNum}`,
    minigameTextureKey: `tex_oprn_charset_actor_poses${profile.minigameSheetNum}`,
    combatTextureKey: `tex_oprn_charset_actor_poses${profile.combatSheetNum}`,
    exploreTextureKey: `tex_oprn_charset_actor_poses${profile.exploreSheetNum}`,
    dramaTextureKey: `tex_oprn_charset_actor_poses${profile.dramaSheetNum}`,
  };
}

const POSE_KIND_LABELS: Record<ActorPoseKind, string> = {
  daily: "포즈 8종 (수면·앉기·감정·부상·액션)",
  minigame: "미니게임·생활 8종 (낚시·채광·농사·요리·퍼즐·춤)",
  combat: "액션전투 8종 (전력질주·구르기·검베기·창찌르기·활·방패·기모으기·쓰러짐)",
  explore: "탐험·잠입 8종 (점프·살금걸음·당기기·횃불·아이템획득·엿보기·미끄러짐·상태이상)",
  drama: "드라마·감정 8종 (웃음울음·분노삐짐·건배식사·경례손인사·대화·연애선물·연구·졸음)",
};

function sheetNumForKind(profile: ActorPoseProfile, kind: ActorPoseKind): number | undefined {
  switch (kind) {
    case "daily":
      return profile.dailySheetNum;
    case "minigame":
      return profile.minigameSheetNum;
    case "combat":
      return profile.combatSheetNum;
    case "explore":
      return profile.exploreSheetNum;
    case "drama":
      return profile.dramaSheetNum;
  }
}

function poseSheetAsset(sheetNum: number, profile: ActorPoseProfile, kind: ActorPoseKind): EasyRpgCharsetAsset {
  const fileName = `ActorPoses${sheetNum}.png`;
  const kindLabel = POSE_KIND_LABELS[kind];
  return {
    category: "charset",
    id: `oprn-charset-actor-poses${sheetNum}`,
    name: `ActorPoses${sheetNum} · ${profile.shortName} ${kindLabel} · OPRN`,
    sourcePath: "char-gen-v2/catalog/actor-poses/install-manifest.json",
    path: `assets/generated/charsets/${fileName}`,
    fileName,
    textureKey: `tex_oprn_charset_actor_poses${sheetNum}`,
    group: "OPRN 포즈",
  };
}

const ALL_POSE_KINDS: readonly ActorPoseKind[] = ["daily", "minigame", "combat", "explore", "drama"];

export const ACTOR_POSES_CHARSET_ASSETS: readonly EasyRpgCharsetAsset[] = ACTOR1_POSE_PROFILES.flatMap((profile) =>
  ALL_POSE_KINDS.flatMap((kind) => {
    const sheetNum = sheetNumForKind(profile, kind);
    return sheetNum !== undefined ? [{ sheetNum, asset: poseSheetAsset(sheetNum, profile, kind) }] : [];
  }),
)
  .sort((a, b) => a.sheetNum - b.sheetNum)
  .map((entry) => entry.asset);

export const ACTOR_POSES_CHARSET_RESOURCE_IDS: readonly string[] = ACTOR_POSES_CHARSET_ASSETS.flatMap((asset) => [asset.id, asset.textureKey]);

export function resolveActorPosesCharsetUrl(resourceId: string): string | null {
  const asset = ACTOR_POSES_CHARSET_ASSETS.find((entry) => entry.id === resourceId || entry.textureKey === resourceId);
  return asset ? `/${asset.path}` : null;
}

interface PoseSlotTemplate {
  readonly kind: ActorPoseKind;
  readonly characterIndex: number;
  readonly label: (profile: ActorPoseProfile) => string;
  readonly actionTags: readonly string[];
  readonly appearance: (profile: ActorPoseProfile) => string;
}

const POSE_SLOT_TEMPLATES: readonly PoseSlotTemplate[] = [
  // ── Odd Sheet: Daily & Cutscene (Slots 0..7) ──
  {
    kind: "daily",
    characterIndex: 0,
    label: (p) => `잠자는 ${p.shortName} (${p.sourceTag})`,
    actionTags: ["잠자는", "누워있는", "수면", "침대", "sleep", "포즈"],
    appearance: (p) => `${p.summary}이(가) 두 눈을 평온히 감고 양팔을 배 위에 모아 하늘을 보고 누워 숨 쉬며 자는 24×32 포즈 칩.`,
  },
  {
    kind: "daily",
    characterIndex: 1,
    label: (p) => `앉아있는 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["앉기", "의자", "벤치", "휴식", "식탁", "sit", "포즈"],
    appearance: (p) => `${p.summary}이(가) 의자나 벤치에 앉아 무릎 위에 손을 얹은 4방향(정면·좌·우 L자·뒷모습) 착석 포즈 칩.`,
  },
  {
    kind: "daily",
    characterIndex: 2,
    label: (p) => `감정 연출 ${p.shortName} (${p.sourceTag} · 만세·놀람·숙임·기도)`,
    actionTags: ["만세", "승리", "놀람", "좌절", "고개숙임", "기도", "컷신", "감정", "emote", "포즈"],
    appearance: (p) => `${p.summary}의 컷신 감정 4종(위=만세 승리, 오른쪽=화들짝 놀람, 아래=고개 숙임/좌절, 왼쪽=두 손 모아 기도).`,
  },
  {
    kind: "daily",
    characterIndex: 3,
    label: (p) => `부상·무릎꿇은 ${p.shortName} (${p.sourceTag})`,
    actionTags: ["부상", "무릎꿇기", "기절", "패배", "헐떡임", "전투", "hurt", "포즈"],
    appearance: (p) => `${p.summary}이(가) 한쪽 무릎을 땅에 꿇고 상처를 감싼 채 어깨를 들썩이며 헐떡이는 부상 포즈(정면·좌·우).`,
  },
  {
    kind: "daily",
    characterIndex: 4,
    label: (p) => `사다리 오르는 ${p.shortName} (${p.sourceTag})`,
    actionTags: ["사다리", "등반", "오르기", "절벽", "던전", "climb", "포즈"],
    appearance: (p) => `${p.summary}이(가) 뒷모습으로 양손과 양발을 교대하며 사다리나 절벽을 오르는 3프레임 등반 포즈.`,
  },
  {
    kind: "daily",
    characterIndex: 5,
    label: (p) => `수영하는 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["수영", "헤엄", "물", "바다", "호수", "swim", "포즈"],
    appearance: (p) => `${p.summary}이(가) 허리 아래는 물에 잠기고 수면 물결 위로 상반신만 나와 4방향으로 팔을 저어 헤엄치는 수영 포즈.`,
  },
  {
    kind: "daily",
    characterIndex: 6,
    label: (p) => `쪼그려 채집·조사하는 ${p.shortName} (${p.sourceTag})`,
    actionTags: ["채집", "조사", "줍기", "약초", "보물", "쪼그려", "gather", "포즈"],
    appearance: (p) => `${p.summary}이(가) 무릎을 굽혀 쪼그려 앉아 바닥의 약초·아이템을 양손으로 살피고 줍는 채집·조사 포즈(정면·좌·우).`,
  },
  {
    kind: "daily",
    characterIndex: 7,
    label: (p) => `일상 ${p.shortName} (${p.sourceTag} · 팔짱·독서)`,
    actionTags: ["팔짱", "독서", "책읽기", "지도", "일상", "여유", "life", "포즈"],
    appearance: (p) => `${p.summary}의 일상 포즈 4종(아래=팔짱 끼고 끄덕임, 위=정면 책 읽기, 오른쪽·왼쪽=옆모습 책 읽기).`,
  },
  // ── Even Sheet: Minigame & Life-Sim (Slots 0..7) ──
  {
    kind: "minigame",
    characterIndex: 0,
    label: (p) => `낚시하는 ${p.shortName} (${p.sourceTag} · 3방향)`,
    actionTags: ["낚시", "낚싯대", "미니게임", "바다", "강", "fish", "포즈"],
    appearance: (p) => `${p.summary}이(가) 갈색 낚싯대를 캐스팅하고 입질을 기다리다 활처럼 휘어진 대를 힘껏 당기는 3프레임 낚시 포즈(정면·좌·우).`,
  },
  {
    kind: "minigame",
    characterIndex: 1,
    label: (p) => `채광하는 ${p.shortName} (${p.sourceTag} · 곡괭이)`,
    actionTags: ["채광", "곡괭이", "광산", "바위", "미니게임", "mine", "포즈"],
    appearance: (p) => `${p.summary}이(가) 쇠 곡괭이를 머리 위로 치켜들었다 바위를 향해 힘껏 내려찍는 3프레임 채광 포즈(정면·좌·우).`,
  },
  {
    kind: "minigame",
    characterIndex: 2,
    label: (p) => `벌목하는 ${p.shortName} (${p.sourceTag} · 도끼)`,
    actionTags: ["벌목", "도끼", "나무", "장작", "미니게임", "chop", "포즈"],
    appearance: (p) => `${p.summary}이(가) 넓은 은빛 도끼를 뒤로 젖혔다 나무를 향해 베어내는 3프레임 벌목 포즈(정면·좌·우).`,
  },
  {
    kind: "minigame",
    characterIndex: 3,
    label: (p) => `농사짓는 ${p.shortName} (${p.sourceTag} · 호미·물뿌리개)`,
    actionTags: ["농사", "호미", "물뿌리개", "밭", "물주기", "미니게임", "farm", "포즈"],
    appearance: (p) => `${p.summary}의 농사 포즈 4행(아래=정면 호미질, 오른쪽=측면 호미질, 위=정면 물뿌리개, 왼쪽=측면 물뿌리개).`,
  },
  {
    kind: "minigame",
    characterIndex: 4,
    label: (p) => `요리·대장간 제작 ${p.shortName} (${p.sourceTag})`,
    actionTags: ["요리", "프라이팬", "제작", "대장간", "망치질", "미니게임", "craft", "포즈"],
    appearance: (p) => `${p.summary}의 제작 포즈(아래/왼쪽=프라이팬 요리 뒤집기 3F, 위/오른쪽=대장간 망치질 스파크 3F).`,
  },
  {
    kind: "minigame",
    characterIndex: 5,
    label: (p) => `물건 들고 걷는 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["들기", "운반", "상자", "항아리", "퍼즐", "미니게임", "carry", "포즈"],
    appearance: (p) => `${p.summary}이(가) 양팔을 머리 위로 들어 올려 상자·항아리를 받친 채 걷는 4방향 운반 포즈.`,
  },
  {
    kind: "minigame",
    characterIndex: 6,
    label: (p) => `밀기 퍼즐 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["밀기", "상자밀기", "소코반", "퍼즐", "던전", "미니게임", "push", "포즈"],
    appearance: (p) => `${p.summary}이(가) 진행 방향으로 상체를 기울이고 두 손을 뻗어 무거운 돌·상자를 힘껏 미는 4방향 밀기 포즈.`,
  },
  {
    kind: "minigame",
    characterIndex: 7,
    label: (p) => `춤·류트 연주 ${p.shortName} (${p.sourceTag})`,
    actionTags: ["춤", "댄스", "류트", "악기", "연주", "리듬", "축제", "미니게임", "music", "포즈"],
    appearance: (p) => `${p.summary}의 리듬·축제 포즈(아래/위=스텝 춤·박수 3F, 오른쪽/왼쪽=갈색 류트 연주 3F).`,
  },
  // ── Track A: Field Action Combat (ActorPoses17, Slots 0..7) ──
  {
    kind: "combat",
    characterIndex: 0,
    label: (p) => `전력 질주 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["대시", "질주", "달리기", "전력질주", "액션전투", "dash", "포즈"],
    appearance: (p) => `${p.summary}이(가) 상체를 앞으로 숙이고 머리띠를 휘날리며 팔다리를 크게 교차해 달리는 4방향 3프레임 전력 질주 포즈.`,
  },
  {
    kind: "combat",
    characterIndex: 1,
    label: (p) => `구르기 회피 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["구르기", "회피", "닷지", "액션전투", "무적회피", "dodge", "포즈"],
    appearance: (p) => `${p.summary}이(가) 낮게 도약해 몸을 공처럼 말아 전방 회전한 뒤 무릎을 굽혀 착지하는 4방향 3프레임 구르기 회피 포즈.`,
  },
  {
    kind: "combat",
    characterIndex: 2,
    label: (p) => `한손검 베기 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["검베기", "베기", "공격", "한손검", "스윙", "액션전투", "slash", "포즈"],
    appearance: (p) => `${p.summary}이(가) 은빛 검을 치켜들었다 초승달 검광 궤적을 그리며 베어내는 4방향 3프레임 검 스윙 포즈.`,
  },
  {
    kind: "combat",
    characterIndex: 3,
    label: (p) => `창·지팡이 찌르기 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["창찌르기", "찌르기", "창", "런지", "액션전투", "thrust", "포즈"],
    appearance: (p) => `${p.summary}이(가) 창자루를 허리 뒤로 당겼다 날카로운 창끝 충격파와 함께 전방으로 찌르는 4방향 3프레임 런지 포즈.`,
  },
  {
    kind: "combat",
    characterIndex: 4,
    label: (p) => `활 사격 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["활", "궁수", "화살", "사격", "원거리", "액션전투", "bow", "포즈"],
    appearance: (p) => `${p.summary}이(가) 나무 활을 들어 시위를 만작으로 당겼다 화살을 발사하는 4방향 3프레임 활 사격 포즈.`,
  },
  {
    kind: "combat",
    characterIndex: 5,
    label: (p) => `방패 막기·패링 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["방패", "막기", "가드", "방어", "패링", "액션전투", "guard", "포즈"],
    appearance: (p) => `${p.summary}이(가) 철제 연방패를 가슴 앞에 단단히 세워 적의 타격 불꽃을 버텨내는 4방향 방패 가드 포즈.`,
  },
  {
    kind: "combat",
    characterIndex: 6,
    label: (p) => `기 모으기·오라 해방 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["기모으기", "차징", "오라", "필살기", "스킬시전", "액션전투", "charge", "포즈"],
    appearance: (p) => `${p.summary}이(가) 무릎을 낮춰 황금빛·푸른 오라를 응축했다가 양팔을 벌려 해방하는 4방향 3프레임 차징 포즈.`,
  },
  {
    kind: "combat",
    characterIndex: 7,
    label: (p) => `강한 피격·비틀거림 ${p.shortName} (${p.sourceTag})`,
    actionTags: ["피격", "넉백", "비틀거림", "전투불능", "쓰러짐", "액션전투", "ko", "포즈"],
    appearance: (p) => `${p.summary}이(가) 강한 타격 충격에 상체가 뒤로 젖혀지고 무릎이 꺾이며 비틀거리는 전투 피격 포즈.`,
  },
  // ── Track B: Exploration, Stealth & Gimmicks (ActorPoses18, Slots 0..7) ──
  {
    kind: "explore",
    characterIndex: 0,
    label: (p) => `점프·도약 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["점프", "도약", "뛰어넘기", "절벽점프", "탐험", "jump", "포즈"],
    appearance: (p) => `${p.summary}이(가) 무릎을 굽혀 움츠렸다 양팔을 들고 공중 도약한 뒤 쿠션 착지하는 4방향 3프레임 점프 포즈.`,
  },
  {
    kind: "explore",
    characterIndex: 1,
    label: (p) => `살금살금 은신 보행 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["잠입", "은신", "살금살금", "스텔스", "탐험", "sneak", "포즈"],
    appearance: (p) => `${p.summary}이(가) 상체를 낮추고 주변을 경계하며 발끝으로 조용히 이동하는 4방향 3프레임 은신 보행 포즈.`,
  },
  {
    kind: "explore",
    characterIndex: 2,
    label: (p) => `밧줄·상자 당기기 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["당기기", "밧줄", "상자당기기", "퍼즐", "탐험", "pull", "포즈"],
    appearance: (p) => `${p.summary}이(가) 양손으로 밧줄·손잡이를 쥐고 체중을 뒤로 실어 힘껏 당기는 4방향 퍼즐 당기기 포즈.`,
  },
  {
    kind: "explore",
    characterIndex: 3,
    label: (p) => `횃불 들고 탐색 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["횃불", "등불", "동굴탐험", "어둠", "던전", "탐험", "torch", "포즈"],
    appearance: (p) => `${p.summary}이(가) 주황·황금 불꽃이 일렁이는 나무 횃불을 높이 치켜들고 어두운 던전을 걷는 4방향 3프레임 탐색 포즈.`,
  },
  {
    kind: "explore",
    characterIndex: 4,
    label: (p) => `아이템 획득·레버 작동 ${p.shortName} (${p.sourceTag})`,
    actionTags: ["아이템획득", "보물상자", "팡파레", "레버", "스위치", "탐험", "item_get", "포즈"],
    appearance: (p) => `${p.summary}의 탐험 상호작용 포즈(아래/위=양손 머리 위로 황금 보물을 들어 올리는 획득 팡파레 3F, 좌/우=철제 레버 당기기 3F).`,
  },
  {
    kind: "explore",
    characterIndex: 5,
    label: (p) => `엿보기·엿듣기 ${p.shortName} (${p.sourceTag})`,
    actionTags: ["엿보기", "엿듣기", "빼꼼", "정찰", "경계", "탐험", "peek", "포즈"],
    appearance: (p) => `${p.summary}의 잠입 정찰 포즈(위=문에 귀 대고 엿듣기, 좌/우=벽 모서리 빼꼼 엿보기, 아래=손차양 두리번 경계).`,
  },
  {
    kind: "explore",
    characterIndex: 6,
    label: (p) => `얼음 미끄러짐·균형 잡기 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["미끄러짐", "얼음바닥", "균형잡기", "외줄타기", "빙판", "탐험", "slide", "포즈"],
    appearance: (p) => `${p.summary}이(가) 미끄러운 빙판 위에서 양팔을 수평으로 벌려 허우적거리며 활주하는 4방향 3프레임 슬라이드 포즈.`,
  },
  {
    kind: "explore",
    characterIndex: 7,
    label: (p) => `상태이상 ${p.shortName} (${p.sourceTag} · 현기증·추위·중독·감전)`,
    actionTags: ["상태이상", "현기증", "혼란", "추위", "빙결", "중독", "독", "감전", "마비", "status", "포즈"],
    appearance: (p) => `${p.summary}의 필드 상태이상 4종(아래=노란 별 현기증, 왼쪽=추위 떨림, 오른쪽=보라 독기운 중독, 위=노란 스파크 감전 마비).`,
  },
  // ── Track C: Drama, Emotion & Romance (ActorPoses19, Slots 0..7) ──
  {
    kind: "drama",
    characterIndex: 0,
    label: (p) => `박장대소·오열 ${p.shortName} (${p.sourceTag})`,
    actionTags: ["박장대소", "웃음", "폭소", "오열", "울음", "눈물", "감정", "드라마", "laugh_cry", "포즈"],
    appearance: (p) => `${p.summary}의 극적 감정 포즈(아래/오른쪽=배를 잡고 어깨를 들썩이며 호탕하게 웃기 3F, 위/왼쪽=손으로 눈물을 훔치며 오열하기 3F).`,
  },
  {
    kind: "drama",
    characterIndex: 1,
    label: (p) => `분노 발구르기·삐짐 ${p.shortName} (${p.sourceTag})`,
    actionTags: ["분노", "화남", "발구르기", "삐짐", "한숨", "토리짐", "감정", "드라마", "angry_pout", "포즈"],
    appearance: (p) => `${p.summary}의 감정 연기 포즈(아래/오른쪽=주먹 쥐고 발을 구르며 분노 마크 표시 3F, 위/왼쪽=팔짱 끼고 고개 돌리며 한숨 쉬기 3F).`,
  },
  {
    kind: "drama",
    characterIndex: 2,
    label: (p) => `건배·식사 ${p.shortName} (${p.sourceTag})`,
    actionTags: ["건배", "맥주잔", "음료", "식사", "먹기", "연회", "여관", "드라마", "dine", "포즈"],
    appearance: (p) => `${p.summary}의 여관·연회 포즈(아래/오른쪽=거품 잔을 들어 건배하고 마시기 3F, 위/왼쪽=뼈 있는 고기를 베어 물고 행복하게 씹기 3F).`,
  },
  {
    kind: "drama",
    characterIndex: 3,
    label: (p) => `경례·지목·손인사 ${p.shortName} (${p.sourceTag})`,
    actionTags: ["경례", "손인사", "손흔들기", "가리키기", "지목", "제스처", "드라마", "wave_point", "포즈"],
    appearance: (p) => `${p.summary}의 인사·지시 포즈(위=차렷 거수경례 2F, 좌/우=전방 손가락 지목 2F, 아래=머리 위로 반갑게 손 흔들기 2F).`,
  },
  {
    kind: "drama",
    characterIndex: 4,
    label: (p) => `대화 제스처 ${p.shortName} (${p.sourceTag} · 4방향)`,
    actionTags: ["대화", "말하기", "설명", "회화", "손짓", "컷신", "드라마", "talk", "포즈"],
    appearance: (p) => `${p.summary}이(가) 자연스러운 손짓과 고개 끄덕임을 섞어 상대와 대화하는 4방향 3프레임 회화 연기 포즈.`,
  },
  {
    kind: "drama",
    characterIndex: 5,
    label: (p) => `연애·꽃다발 선물·수줍음 ${p.shortName} (${p.sourceTag})`,
    actionTags: ["연애", "로맨스", "꽃다발", "선물", "고백", "수줍음", "홍조", "에스코트", "romance", "포즈"],
    appearance: (p) => `${p.summary}의 로맨스 연출 포즈(위=다정하게 손 내밀기, 좌/우=분홍 꽃다발 공손히 건네기, 아래=붉어진 볼을 감싸는 수줍음).`,
  },
  {
    kind: "drama",
    characterIndex: 6,
    label: (p) => `집필·연금술 연구 ${p.shortName} (${p.sourceTag})`,
    actionTags: ["집필", "깃펜", "일기", "서류", "연금술", "포션조제", "연구", "드라마", "study", "포즈"],
    appearance: (p) => `${p.summary}의 학구·제작 포즈(아래/위=양피지와 깃펜 집필 3F, 좌/우=에메랄드 약병을 흔들어 포션을 조제하는 연금술 3F).`,
  },
  {
    kind: "drama",
    characterIndex: 7,
    label: (p) => `기지개·꾸벅 졸기 ${p.shortName} (${p.sourceTag})`,
    actionTags: ["기지개", "하품", "졸음", "꾸벅졸기", "피곤", "일상", "드라마", "doze", "포즈"],
    appearance: (p) => `${p.summary}의 휴식·졸음 포즈(아래/오른쪽=양팔 머리 위로 쭉 기지개 켜기 3F, 위/왼쪽=서서 꾸벅 졸다 화들짝 깨기 3F).`,
  },
];

/** 조수가 Actor1 8인(Actor1:0~7)의 320종 포즈(일상·생활 128종 + 전투·탐험·드라마 트랙 A·B·C 192종, ActorPoses1~40)를 찾는 시맨틱 라벨. */
export const ACTOR_POSES_CHARSET_SEMANTICS: readonly CharsetSemanticEntry[] = ACTOR1_POSE_PROFILES.flatMap((profile) =>
  POSE_SLOT_TEMPLATES.flatMap((tpl): readonly CharsetSemanticEntry[] => {
    const sheetNum = sheetNumForKind(profile, tpl.kind);
    if (sheetNum === undefined) return [];
    const tags = Array.from(new Set([...profile.charTags, ...tpl.actionTags]));
    return [
      {
        textureKey: `tex_oprn_charset_actor_poses${sheetNum}`,
        characterIndex: tpl.characterIndex,
        label: tpl.label(profile),
        gender: profile.gender,
        ...(profile.age ? { age: profile.age } : {}),
        tags,
        appearance: tpl.appearance(profile),
      },
    ];
  }),
);
