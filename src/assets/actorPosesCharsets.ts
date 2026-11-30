// char-gen-v2 포즈 파이프라인(Carbon High) 정본 16시트 128슬롯 만석 (Actor1:0~7 × 2시트 · ActorPoses1~16). RM2K3 CharSet 규격 288×256.
// 정본 원본·굽기: /home/main/char-gen-v2/catalog/actor-poses/ (`char-gen-v2 install-poses --oprn <루트> [--check]`).
// - 홀수 시트 (ActorPoses1·3·5·7·9·11·13·15, 슬롯 0~7): 수면 · 의자앉기 · 컷신감정4종 · 부상무릎꿇기 · 사다리 · 수영 · 채집 · 팔짱/독서
// - 짝수 시트 (ActorPoses2·4·6·8·10·12·14·16, 슬롯 0~7): 낚시 · 채광 · 벌목 · 농사(호미/물주기) · 요리/망치질 · 들기운반 · 밀기 · 춤/류트
// 가로 특수 포즈(side 32×24 · sprawl 32×24) 및 전체 투명 GIF는 public/assets/generated/actor-poses/ 에 함께 설치된다.
import type { CharsetAge, CharsetGender, CharsetSemanticEntry } from "@/assets/charsetSemantics";
import type { EasyRpgCharsetAsset } from "@/assets/easyrpgRtp";

export const ACTOR_POSES_TEXTURE = "tex_oprn_charset_actor_poses1";
export const ACTOR_POSES2_TEXTURE = "tex_oprn_charset_actor_poses2";

interface ActorPoseProfile {
  readonly actorIndex: number;
  readonly dailySheetNum: number;
  readonly minigameSheetNum: number;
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
    shortName: "파란 모자 여성 마법사",
    sourceTag: "Actor1:7",
    gender: "female",
    age: "youth",
    summary: "주황 띠 파란 챙모자와 검은 긴 머리·황금장식 파란 로브의 여성 마법사(Actor1:7)",
    charTags: ["마법사", "파란모자", "파란로브", "흑발", "검은 머리", "여성", "Actor1", "Actor1:7"],
  },
];

function poseSheetAsset(sheetNum: number, profile: ActorPoseProfile, kind: "daily" | "minigame"): EasyRpgCharsetAsset {
  const fileName = `ActorPoses${sheetNum}.png`;
  const kindLabel =
    kind === "daily"
      ? "포즈 8종 (수면·앉기·감정·부상·액션)"
      : "미니게임·생활 8종 (낚시·채광·농사·요리·퍼즐·춤)";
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

export const ACTOR_POSES_CHARSET_ASSETS: readonly EasyRpgCharsetAsset[] = ACTOR1_POSE_PROFILES.flatMap((profile) => [
  poseSheetAsset(profile.dailySheetNum, profile, "daily"),
  poseSheetAsset(profile.minigameSheetNum, profile, "minigame"),
]);

export const ACTOR_POSES_CHARSET_RESOURCE_IDS: readonly string[] = ACTOR_POSES_CHARSET_ASSETS.flatMap((asset) => [asset.id, asset.textureKey]);

export function resolveActorPosesCharsetUrl(resourceId: string): string | null {
  const asset = ACTOR_POSES_CHARSET_ASSETS.find((entry) => entry.id === resourceId || entry.textureKey === resourceId);
  return asset ? `/${asset.path}` : null;
}

interface PoseSlotTemplate {
  readonly kind: "daily" | "minigame";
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
];

/** 조수가 Actor1 8인(Actor1:0~7)의 128종 포즈(일상·컷신 8종 + 미니게임·생활 8종 × 8인)를 찾는 시맨틱 라벨. */
export const ACTOR_POSES_CHARSET_SEMANTICS: readonly CharsetSemanticEntry[] = ACTOR1_POSE_PROFILES.flatMap((profile) =>
  POSE_SLOT_TEMPLATES.map((tpl): CharsetSemanticEntry => {
    const sheetNum = tpl.kind === "daily" ? profile.dailySheetNum : profile.minigameSheetNum;
    const tags = Array.from(new Set([...profile.charTags, ...tpl.actionTags]));
    return {
      textureKey: `tex_oprn_charset_actor_poses${sheetNum}`,
      characterIndex: tpl.characterIndex,
      label: tpl.label(profile),
      gender: profile.gender,
      ...(profile.age ? { age: profile.age } : {}),
      tags,
      appearance: tpl.appearance(profile),
    };
  }),
);
