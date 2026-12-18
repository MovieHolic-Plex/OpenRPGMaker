import type { ConceptBundleRecord } from "./conceptBundle";
import type { InteriorFurnitureSnap, InteriorRoomKindRecord } from "./interior";
import type { TilesetReferenceCategory } from "../tilesetReferences";
import type { ObjectSpecV1 } from "../objectSpec";

export type MapId = string;
export type TilesetId = string;
export type FlagName = string;
export type ActorId = string;
export type ClassId = string;
export type SkillId = string;
export type ItemId = string;
export type CropId = string;
export type EquipmentId = string;
export type EnemyId = string;
export type TroopId = string;
export type StateId = string;
export type BattleAnimationId = string;
export type MonsterSpeciesId = string;
export type MonsterInstanceId = string;

export type Dir = "down" | "left" | "right" | "up";

/** 프로젝트 기본 런타임 언어 설정. 생략 시 한국어(구 프로젝트 호환), "auto" 는 플레이어 기기 언어. */
export type ProjectLanguage = "ko" | "en" | "ja" | "zh" | "auto";
/** 단일 로캘의 콘텐츠 번역 테이블(결정론적 문자열 키 → 번역문). */
export type ProjectLocalizationTable = Record<string, string>;
/** 로캘 코드("en", "ja", "zh" 등) → 번역 테이블. */
export type ProjectLocalizations = Record<string, ProjectLocalizationTable>;

export interface AssetRef {
  type: "bundled" | "uploaded";
  id: string;
}

export type ResourceKind =
  | "chipset"
  | "charset"
  | "battle"
  | "battleCharset"
  | "battleWeapon"
  | "backdrop"
  | "gameOver"
  | "monster"
  | "faceset"
  | "picture"
  /** 아이템·장비·스킬·상태 아이콘 한 장(32×32 투명 PNG, 에셋 스토어 아이콘 팩). */
  | "icon"
  | "movie"
  | "system"
  | "system2"
  | "title"
  | "music"
  | "sound";

export type MonsterMetadata = {
  readonly name: string;
  readonly tags: readonly string[];
  readonly description: string;
};

/** Raw resource IDs; absent fields inherit bundled metadata. */
export type MonsterMetadataOverrides = Record<string, Partial<MonsterMetadata>>;

export type AudioResourceKind = "music" | "sound";

/** Raw resource IDs: absent key inherits; an empty string explicitly clears. */
export interface AudioDescriptionOverrides {
  readonly music?: Readonly<Record<string, string>>;
  readonly sound?: Readonly<Record<string, string>>;
}

export interface ResourceProfile {
  /** Authoring-only metadata; sprite slots and standalone faces are classified independently. */
  graphicAttributes?: import("../characterGraphics").GraphicAttributes;
  graphicNote?: string;
  characterSlots?: import("../characterGraphics").CharacterGraphicSlot[];
  kind: ResourceKind;
  name: string;
  tileWidth?: number;
  tileHeight?: number;
  imageWidth?: number;
  imageHeight?: number;
  assetId?: string;
}

export interface PassFlag {
  up: boolean;
  down: boolean;
  left: boolean;
  right: boolean;
}

/**
 * 필드 주인공 이동 물리 모드.
 * - "grid": 고전 RPG Maker/포켓몬식 1칸(16px) 단위 타일 스텝 이동(기본, 0% 회귀).
 * - "pixel": 서브타일(1px/연속 실수) 8방향 자유 이동 + 모서리 슬라이딩 + 서브타일 충돌체.
 */
export type MovementMode = "grid" | "pixel";

/** 맵별 이동 모드 오버라이드. 생략/"inherit" = 프로젝트·액션 전투 기본 규칙을 따른다. */
export type MapMovementMode = "inherit" | MovementMode;

/**
 * 서브타일 이동("pixel") 모드에서 막힌(X) 타일 한 칸(16×16)이 갖는 세부 충돌 형상.
 * - "none": 지형 차단 없음(열림)
 * - "full": 칸 전체(16×16) 차단
 * - "bottomHalf" | "topHalf" | "leftHalf" | "rightHalf": 상/하/좌/우 절반(8px) 차단
 * - "wallBase": 하단 6px 얇은 기단·난간 차단
 * - "pillar": 중앙 원형 기둥·나무 밑동·배럴·횃불(r ≈ 0.32 타일) 차단 — 360° 모서리 활주
 * - "slopeNE" | "slopeNW" | "slopeSE" | "slopeSW": 45° 대각선 벽·물가 모서리 차단(이름은 막힌 삼각 영역 방향)
 * - "q1".."q15": 2×2 서브타일(8×8px 4분면: 1=NW, 2=NE, 4=SW, 8=SE) 비트마스크 차단
 */
export type TileCollisionShapeCode =
  | "none"
  | "full"
  | "bottomHalf"
  | "topHalf"
  | "leftHalf"
  | "rightHalf"
  | "wallBase"
  | "pillar"
  | "slopeNE"
  | "slopeNW"
  | "slopeSE"
  | "slopeSW"
  | "q1"
  | "q2"
  | "q3"
  | "q4"
  | "q5"
  | "q6"
  | "q7"
  | "q8"
  | "q9"
  | "q10"
  | "q11"
  | "q12"
  | "q13"
  | "q14"
  | "q15";

export interface TileAiMetadata {
  label: string;
  description: string;
  // 검색용 커스텀 태그(맵 인터뷰/사용자 입력). list_resources(tile) 검색에 히트한다.
  tags?: string[];
  role?: string;
  repeatability?: "auto" | "center" | "fixed" | "repeat";
  defaultLayer?: TileGroupLayer;
  // 하위에 그릴 때 투명 픽셀 아래에 함께 깔 타일. "none" 은 받침 없이 그대로 둔다.
  layerBacking?: "none" | number;
  terrainTag?: number;
  passage?: "passable" | "solid" | "star";
  confidence?: number | "high" | "low" | "medium";
  origin?: "user" | "ai";
  locked?: boolean;
  source?: TileMetadataSource;
  userLocked?: boolean;
}

export type TileMetadataSource = "ai" | "bundled-default" | "imported" | "unknown" | "user";

export interface CharsetLabelOverride {
  readonly textureKey: string;
  readonly characterIndex: number;
  readonly label: string;
  readonly tags?: readonly string[];
  readonly origin?: "user" | "ai";
  /**
   * "uploaded" = 업로드 캐릭터 시트(textureKey 가 에셋 id) 칸의 설명. 기본 목록에 없는 칸이면 NPC 그림 목록에 새 항목으로 더한다 —
   * 에셋 스토어 팩의 캐릭터(StorePackCharacter)가 이 길로 들어와 조수가 외형으로 고른다.
   */
  readonly spriteType?: "uploaded";
  readonly gender?: "male" | "female" | "none";
  readonly age?: "child" | "youth" | "middle" | "elder";
  /** 외형 한두 문장(검색 결과 description). */
  readonly appearance?: string;
}

export type TileGroupRole = "building" | "castle" | "fence" | "roof" | "terrain" | "water" | "wall" | "prop";

export type TileGroupLayer = "lower" | "upper" | "event" | "mixed";

export type LintSeverity = "error" | "info" | "warning";

export interface TileGroupJunctionRule {
  withRole: TileGroupRole;
  side: "below" | "above" | "leftOf" | "rightOf";
  action: "omit" | "replace";
  atRoles?: string[];
  replaceWith?: number[];
}

export interface TileGroupOverlayRule {
  when: "diagonalCorner" | "innerCorner" | "ridge" | "eaveEnd";
  tileIds: number[];
}

export interface TileGroupSourceBlock {
  column: number;
  row: number;
  sourceRect: {
    x: number;
    y: number;
    width: number;
    height: number;
  };
  tileIds: number[];
}

/**
 * 배치 면(2026-08-30) — "이 물건은 어떤 자리에 놓이는가"를 **기계가 검사할 수 있게** 적은 것.
 *
 * 이 어휘가 생기기 전에는 같은 뜻이 세 군데에 흩어져 있었고 셋 다 집행되지 않았다:
 *  (a) `TileGroupMetadata.placementRules` / `StructureKitAiMeta.placementRules` 자유 문장 —
 *      AI 프롬프트에 100자로 잘려 들어가는 산문. 아무도 검사하지 않는다.
 *  (b) `interiorRoomPipeline.PROP_SURFACE` 상수표 — 실내 절차 생성 전용, 편집 UI 없음.
 *  (c) 「화덕은 북벽에 붙여 배치」 같은 **주석**과 그 뜻을 손으로 다시 구현한 절차 코드.
 * 이제 (a)는 사람이 읽는 설명, 이것은 기계가 읽는 조건이다. (b)는 이 어휘로 값을 갈아탔다.
 *
 * 판정 규약은 placementSurface.ts 한 곳에만 있다 — 여기 두면 타입 순환이 생긴다.
 */
export type PlacementZone =
  /** 아무 바닥이나 — 발밑이 통행 가능하면 통과. */
  | "anyFloor"
  /** 빈 땅 — 사각 **전체**가 통행 가능. 집처럼 큰 것이 벽·물 위에 겹치는 걸 막는다. */
  | "clearArea"
  /** 벽에서 떨어진 바닥 — 발밑이 바닥이고 네 방향 어느 쪽도 벽이 아니다. */
  | "openFloor"
  /** 벽에 붙은 바닥 — 발밑이 바닥이고 지정한 방향이 벽. `facing` 이 여기서만 뜻을 가진다. */
  | "againstWall"
  /** 구석 바닥 — 발밑이 바닥이고 세로 한 쪽 + 가로 한 쪽이 모두 벽. */
  | "corner"
  /** 벽면 — 발밑 자체가 벽. 창문·그림·아궁이처럼 벽에 매다는 것. */
  | "wallFace";

/** 방향. "any" 는 네 방향 중 아무거나 하나. */
export type PlacementFacing = "north" | "south" | "east" | "west" | "any";

/**
 * 구조물 킷 하나에 붙는 배치 조건.
 * hard = 어기면 **찍히지 않는다**(사람은 토스트로 이유를 본다, AI 는 ToolError).
 * soft = 찍히지만 경고를 남긴다.
 */
export interface PlacementSurfaceCondition {
  id: string;
  zone: PlacementZone;
  /** `againstWall` 에서만 뜻이 있다. 생략 = "any". */
  facing?: PlacementFacing;
  strength: "hard" | "soft";
  /** 사람에게 보일 한 줄. 없으면 zone·facing 으로 자동 생성한다. */
  message?: string;
}

export type ClusterRuleStrength = "hard" | "medium" | "soft";

export interface ClusterRule {
  id: string;
  /** surface: params 는 `{ zone: PlacementZone, facing?: PlacementFacing }`. */
  kind: "adjacency" | "spacing" | "count" | "surface";
  strength: ClusterRuleStrength;
  params: Record<string, unknown>;
  message?: string;
}

export interface TileGroupMetadata {
  id: string;
  name: string;
  role: TileGroupRole;
  defaultLayer: TileGroupLayer;
  tileIds: number[];
  description: string;
  placementRules: string;
  // v3 승인 보캐뷸러리(2026-07-07, 원칙 0 Zero-Trust Perception): 사용자 명시 수락으로
  // 커밋될 때만 "user"가 된다. source와 달리 어떤 자동 경로도 이 값을 "user"로 만들지 않는다
  // (제로 부트스트랩). tileMeta.origin / PalettePreset.origin과 동일 규약.
  origin?: "user" | "ai";
  // 어휘의 속성인 홈 레이어 — 시공 프리미티브가 layer 인자 없이 결정론 배치할 때 소비.
  // perCell은 타일별(tileLayerHome) 판정. 생략 시 defaultLayer에서 유도한다.
  layerHome?: "lower" | "upper" | "perCell";
  confidence?: "high" | "low" | "medium";
  sourceRect?: {
    x: number;
    y: number;
    width: number;
    height: number;
  };
  sourceBlocks?: TileGroupSourceBlock[];
  cellLayers?: ("lower" | "upper")[];
  previewMap?: {
    width: number;
    height: number;
    lowerTiles: number[];
    upperTiles: number[];
  };
  source?: TileMetadataSource;
  patternGrammar?: {
    axis?: "both" | "horizontal" | "vertical";
    kind:
      | "animated_terrain"
      | "autotile_3x3"
      | "event_required_object"
      | "horizontal_expandable"
      | "nine_slice_expandable"
      | "overlay_detail"
      | "repeatable_block"
      | "single"
      | "source_rect"
      | "vertical_expandable";
    minHeight?: number;
    minWidth?: number;
    blockHeight?: number;
    blockWidth?: number;
    parts: {
      role:
        | "bottom"
        | "bottomCap"
        | "bottomLeft"
        | "bottomRight"
        | "center"
        | "left"
        | "leftCap"
        | "repeatBody"
        | "right"
        | "rightCap"
        | "top"
        | "topCap"
        | "topLeft"
        | "topRight";
      tileIds: number[];
    }[];
    preserveCaps: boolean;
    repeat: "body" | "center" | "source_order";
  };
  junctions?: TileGroupJunctionRule[];
  overlays?: TileGroupOverlayRule[];
  rules?: ClusterRule[];
}

export type PaletteSlotRole =
  | "ground"
  | "path"
  | "wall"
  | "water"
  | "decor"
  | "boundary"
  | "roof"
  | "furniture";

export interface PaletteSlot {
  role: PaletteSlotRole;
  tileIds: number[];
  weight?: number;
}

export interface PalettePreset {
  id: string;
  name: string;
  slots: PaletteSlot[];
  origin: "user" | "ai";
  locked?: boolean;
}

// 타일 이식(graft): 다른 번들 타일 그림판의 개별 타일을 이 타일셋의 특정 슬롯에 "부분 로딩"한다.
// - targetTile < count(원본): 기존 슬롯을 덮어쓴다(예: 밴 슬롯 재활용).
// - targetTile >= count(원본): 행 단위 확장 — count 를 tilesPerRow 배수로 늘리고
//   아틀라스가 세로로 자란다. 기존 타일 id 는 절대 변하지 않는다(넘버링 보존).
export interface TileGraft {
  targetTile: number;
  // 소스 타일 그림판의 번들 textureKey (예: "tex_easyrpg_chipset_retro_house").
  sourceChipset: string;
  sourceTile: number;
  /**
   * 소스 그림판의 칸 크기·한 줄 칸 수. 번들 그림판은 키로 안다(bundledChipsetGeometry) — 업로드 그림판(공용 DB 손 도트 기물 아틀라스 등)은
   * 키로 알 수 없어 이식을 만들 때 적는다. 없으면 키로 찾는다. 2026-10-08: 768px(48칸) 공용 기물 아틀라스를 기본 30칸으로 읽어
   * 찍은 냉장고·진열대·목인장이 투명 칸으로 그려졌다.
   */
  sourceTileSize?: number;
  sourceTilesPerRow?: number;
}

/**
 * 타일셋 겉모습: 같은 칩셋으로 지은 게임들이 서로 다른 마을로 보이게, 게임마다 바닥·길·광장 재질(surface)과 나무 수종(trees),
 * 숲 생김새(woods — 그림이 아니라 시공기가 읽는 값)를 하나씩 고른다. 값은 번들 표(assets/beodeulLooks.json)의 선택지 이름.
 */
export interface TilesetLook {
  /** 겉모습 그림판의 번들 textureKey — 프로젝트 문자열 수집(미리 싣기·내보내기)이 이 값으로 그림판을 찾는다. */
  textureKey: string;
  surface?: string;
  trees?: string;
  woods?: string;
  /** 집 벌(assets/houseSets.ts) — 그 게임의 집·가게·여관·높은 곳 건물 그림 가족. 없으면 원래 붉은 기와·목골 가족. */
  houses?: string;
  /** 광장 구성(시공기가 읽는 값) — 모양·가운데 기물·둘레 꾸밈. 없으면 원래 네모 광장과 우물. */
  plaza?: string;
  /** 숲 구성(assets/tilesetStands.ts) — 주 수종·곁 수종·강조 나무·덤불·숲 바닥. 고른 게임은 trees(수종 하나)를 겹치지 않는다. 없으면 원래 숲. */
  stand?: string;
  /** 풀밭 얼룩(시공기가 읽는 값) — 한 맵의 열린 바닥에 섞어 까는 재질 묶음. 없으면 한 가지 바닥. */
  meadow?: string;
  /** 풀 결(시공기가 읽는 값) — 기본 풀 바닥 위에 섞어 까는 통칸 변형·짙고 옅은 결·풀 무늬의 섞음. 없으면 한 칸 풀밭(옛 게임). */
  grain?: string;
  /** 절벽 모습(시공기·지형 생성기가 읽는 값) — 절벽 면 양식 · 단 높이 습관 · 절벽 줄 굽이. 없으면 원래 풀 둑(두 칸 절벽, 굽이 없음). */
  cliff?: string;
  /** 던전 겉가죽의 겉모습(assets/dungeonSkins.ts) — 주제마다 벽 색 줄이 이 이름으로 정해진다. 없으면(옛 게임) 옛 던전 그림. */
  dungeon?: string;
  /** 숲 구성·풀밭 얼룩 그림판의 번들 textureKey — textureKey 와 같은 까닭(프로젝트 문자열 수집이 그림판을 찾는다). */
  standKey?: string;
  /** 물빛(assets/tilesetWater.ts) — 그 게임의 강·못·바다 색. 없으면 원래 물빛. */
  water?: string;
  /** 물 그림판의 번들 textureKey — textureKey 와 같은 까닭(프로젝트 문자열 수집이 그림판을 찾는다). */
  waterKey?: string;
}

// "보이지 않는 하네스" 구조 킷(2026-07-19 v2 설계 §③④ 수직 슬라이스).
// 유저의 반복 붓질에서 감지·등록된 반복 단면 패턴 — 팔레트 스탬프의 데이터 원본.
// rows[r].tiles = 하위 레이어(단면 r행, 좌→우), rows[r].upperTiles = 상위 레이어(-1 = 비움).
export interface StructureKitRow {
  tiles: number[];
  upperTiles?: number[];
}

// 스탬프 출처 유니언: 붓질 학습·DB 작성·실내 카탈로그.
// 이 값은 계보 표시 전용이다 — 편집 잠금은 앨범 엔트리의 source 로 판정한다(structureKitDbTab).
// pack-preset: 사용자가 올린 서드파티 팩을 프리셋으로 구울 때 심은 물체(rpgmakerMv/tilesetPreset.ts).
// workshop: 공방에서 그려 고른 기물을 칩셋에 구운 물체(project/workshopTiles.ts).
export type StructureKitLearnedFrom = "user-paint" | "db-authored" | "interior-catalog" | "pack-preset" | "workshop";

// 구조물 부위(2026-08, kit-parts 제안 §06·§07; 2026-11 상호작용·점원·좌석·탑승 확장) — 타일을 바꾸지 않는 인스턴스 힌트.
// 좌표는 킷 원점 기준 상대(dx,dy) — 시공 시점에 origin을 더해 절대좌표가 된다(`src/project/kitSemantics.ts`).
// 입구(`entrance`)의 워프 칸은 dy + h - 1 행이라는 규약으로 고정한다.
// 부위는 힌트일 뿐이다 — 시공은 이벤트를 심지 않고, 워프·NPC·조사 이벤트는 별 툴 콜이 절대좌표를 보고 만든다.
export type StructureKitPartKind =
  | "entrance" // 건물·문·계단의 출입구(맨 아랫줄 dy+h-1 이 문/워프 칸, approach 또는 (dx, dy+h)가 문앞)
  | "interact" // 간판·자판기·카운터 전면·화덕·모루 등 플레이어가 조사/상호작용하는 칸
  | "keeper"   // 카운터·가판대 뒤에서 점원/주인 NPC 가 서는 칸
  | "seat"     // 의자·벤치·침대 등 앉거나 눕는 칸
  | "board"    // 마차·배·차량 등 탑승/승하차 칸
  | "sign"     // 간판·게시판 그림 칸
  | "anchor"   // 기준점/기상·착지 앵커
  | "window";  // 창문

export interface StructureKitPart {
  id: string;
  kind: StructureKitPartKind;
  dx: number;
  dy: number;
  w: number;
  h: number;
  /** 플레이어가 이 부위에 접근해 조사·진입·탑승하기 위해 서는 상대 좌표(킷 원점 기준). 생략 시 entrance/interact 는 (dx, dy + h) 바로 남쪽 칸. */
  approach?: { readonly dx: number; readonly dy: number };
  /** 플레이어(또는 keeper NPC)가 이 부위에서 바라보는 방향. */
  facing?: Dir;
  note?: string;
}

/**
 * 무한 증분 축(2026-08-30) — 벽·울타리처럼 끝이 없는 구조물이 **어느 방향으로** 이어지는가.
 * 값 어휘는 `TileGroupMetadata.patternGrammar.axis` 와 같다 — AI 가 이미 그 단어를 읽고 있다.
 */
export type StructureGrowthAxis = "horizontal" | "vertical" | "both";

/**
 * 칸 하나에 붙는 힌트(2026-08-30).
 *
 * `parts` 가 사각 영역의 **역할**(입구·창문·간판·자리)을 적는다면 이쪽은 칸 하나의
 * **이어붙임 성질과 설명**을 적는다 — 「이 벽 몸통은 세로로 증분 가능」처럼. 둘을 한
 * 목록으로 합치지 않는 이유: 부위는 워프·간판 좌표를 만드는 인스턴스 힌트이고, 증분 축은
 * 시공 프리미티브가 반복 횟수를 정할 때 읽는 타일링 규칙이다. 소비자가 다르다.
 *
 * 좌표는 킷 원점 기준 상대(dx,dy). 타일을 바꾸지 않는 순수 메타다.
 */
export interface StructureKitCellHint {
  dx: number;
  dy: number;
  /** 이 칸을 그 축으로 무한히 이어도 그림이 성립하는가. */
  growth?: StructureGrowthAxis;
  /** 사람이 적는 한 줄 설명. AI 가 그대로 읽는다. */
  note?: string;
}

/**
 * 구조물의 AI 어휘 메타데이터(2026-08-28).
 * 필드명은 TileGroupMetadata / TileAiMetadata 와 의도적으로 같다 — AI 가 이미 그 단어들을 읽고 있다.
 * 구조물은 사람이 모양을 만들어 이름 붙이면 AI 가 그 이름으로 골라 시공하는 어휘이므로,
 * "이게 뭔지"와 "어디에 놓는지"가 없으면 AI 는 이름만 보고 추측할 수밖에 없다.
 */
export interface StructureKitAiMeta {
  /** 이게 무엇인지. TileGroupMetadata.description 과 같은 이름. */
  description: string;
  /** 어디에 어떻게 놓는지 — **사람이 읽는 문장**. TileGroupMetadata.placementRules 와 같은 이름. */
  placementRules: string;
  /**
   * 어디에 놓는지 — **기계가 검사하는 조건**(2026-08-30).
   * placementRules 는 프롬프트에 100자로 잘려 들어가는 산문이라 아무도 지키게 만들 수 없었다.
   * 이쪽은 찍는 순간 실제로 검사한다(사람 스탬프).
   * 비었거나 없으면 검사 없음 — 하위 호환.
   */
  placement?: PlacementSurfaceCondition[];
  /** 검색·매칭용. TileAiMetadata.tags 와 같은 이름. */
  tags?: string[];
  /**
   * 같은 타일셋의 새 키트 가족이 이 키트를 대신한다(값 = 새 가족의 id 머리). 정의에는 남아 옛 저장본·id 로 부른 찍기는 그대로 되지만,
   * 조수에게 권하는 목록(list_structure_kits · list_spatial_designs · 물건 사전)에는 나오지 않는다 — 한 게임 안에서 건물 가족이 섞이지 않게.
   */
  supersededBy?: string;
  /** 분류. TileGroupRole enum 재사용. */
  role?: TileGroupRole;
  /**
   * 가로로 이어 찍어도 되는지. 팔레트 반복의 기본값이 3 이라,
   * 이 값이 없으면 우물·간판 같은 완결 구조물도 3개 이어 찍힌다.
   * TileAiMetadata 는 4값이지만 "center" 는 구조물에 뜻이 없어 2값으로 줄인다.
   * undefined 는 현재 동작(kind === "section" → 반복) 유지 — 하위 호환.
   */
  repeatability?: "repeat" | "fixed";
  /**
   * 무한 확장 축(2026-08-30) — `repeatability` 보다 정밀한 표현.
   * 그 두 값(repeat/fixed)은 **가로 전용**이라 「세로로만 이어지는 벽」을 적을 수 없었다.
   * 이 값이 있으면 이것이 정본이고, 없으면 repeatability → kind 순으로 떨어진다(하위 호환). 판정은 structureKitGrowthAxes.
   */
  growthAxis?: StructureGrowthAxis;
  /**
   * 홈 레이어 — 「이 구조물은 바닥에 깔리는가 덧그림인가」를 사람이 선언한다.
   * `TileGroupMetadata.layerHome` 과 이름·값이 같다. 없으면 실제 행렬에서 유도한다
   * (structureKitLayerHome) — 유도값과 선언값이 다를 수 있는 것이 요점이다: 사람은
   * 「덧그림으로 써야 하는 구조물」을 바닥 칸으로 그려 둘 수 있다.
   */
  layerHome?: "lower" | "upper" | "perCell";
  /**
   * 어울리는 테마. `InteriorRoomTheme` id(bedroom·tavern…)를 쓰면 실내 방 문법과 어휘가
   * 맞고, 자유 문자열("사막 마을")도 받는다 — AI 가 테마 요청을 이 목록과 맞춘다.
   * enum 으로 좁히지 않은 이유: 실내 7종은 방 채우기 전용 어휘이고 야외 구조물에는 뜻이 없다.
   */
  themes?: string[];
  /**
   * 같은 종류의 다른 그림 — 이 킷이 대신 설 수 있는 원본 킷 id(같은 타일셋, 같은 칸 크기·같은 막힌 칸).
   * 조수 실행은 원본 id 로 온 놓기를 게임 열쇠로 고른 변형으로 찍는다(project/kitLook.ts). 사람 편집은 고른 킷 그대로.
   */
  variantOf?: string;
  /**
   * 변형 선택 범위(기본 "game"):
   * - "game": 한 게임/마을 안에서 같은 종류는 같은 모습으로 통일한다(우물·벤치·가로등·이정표 등 설치물).
   * - "site": 찍는 좌표(mapId|x|y)를 해시에 넣어 한 맵 안에서도 자리마다 다른 변형 도트를 고른다(허수아비·상자·통·화분·장작 등 산재 소품).
   */
  variantScope?: "game" | "site";
  /**
   * 변형 킷에만: 함께 바뀌는 가족의 으뜸 원본 킷 id. 이어 붙는 그림(벽면 ↔ 창 난 벽면)은 한 게임에서 같은 순번의 변형이어야 한다 —
   * 이 값이 있으면 원본을 고를 때 그 으뜸 원본의 이름으로 뽑는다(변형 수가 으뜸과 같아야 순번이 맞는다, 굽기가 맞춘다).
   */
  lookWith?: string;
  /**
   * 실내 방 문법의 의미 역할(bed, stove, …). TileGroupRole 과 축이 달라 이름을 분리한다.
   * 있으면 이 킷은 실내 가구로 취급되고, 방 종류의 requiredRoles 와 맞춘다.
   */
  interiorRole?: string;
  /**
   * 실내 배치 스냅. 있으면 이 킷은 실내 가구다. 파이프라인 전용 테마는 이 값으로 후보 칸을 고른다.
   */
  snap?: InteriorFurnitureSnap;
  /**
   * v3 승인 보캐뷸러리 규약(원칙 0 Zero-Trust Perception).
   * 사용자 명시 수락으로 커밋될 때만 "user" 다 — 어떤 자동 경로도 이 값을 "user" 로 만들지 않는다.
   */
  origin?: "user" | "ai";
  confidence?: "high" | "medium" | "low";
}

export interface SectionStructureKitDef {
  id: string;
  referenceDocuments?: TilesetReferenceCategory[];
  kind: "section";
  name?: string;
  // 반복 단위 크기 — rows.length === height, rows[*].tiles.length === width.
  width: number;
  height: number;
  /**
   * 이 킷이 저작된 아틀라스의 **한 칸 픽셀 크기**(2026-09-22).
   *
   * 왜 칸 수만으로는 부족한가: 같은 그림의 16px 판과 32px 판은 타일 번호와 칸 수가 같고
   * 픽셀만 다르다(LPC 나무 가구가 그렇다). `width`/`height` 만 있으면 어느 판인지 알 수 없어
   * 내보내기·복제·배치가 조용히 반쪽 크기로 어긋난다.
   *
   * 없으면 소유 타일셋의 `tileSize` 로 해석한다(하위 호환). 저장본의 기존 킷에는 이 값이 없다.
   */
  tileSize?: number;
  rows: StructureKitRow[];
  /** 입구·간판·자리 등 부위 목록(상대좌표). */
  parts?: StructureKitPart[];
  /** 칸별 힌트(증분 축·메모). parts 와 달리 한 칸 단위다. 행렬이 있는 section 에만 뜻이 있다. */
  cellHints?: StructureKitCellHint[];
  /** AI 어휘 메타데이터. 없으면 AI 는 이름과 크기만 본다. */
  ai?: StructureKitAiMeta;
  /**
   * 기물 설명서(ObjectSpec v1, 2026-10-20) — object-gen·스토어·에디터가 같이 읽는 단일 정본(2026-10-21 부터 tile-gen 은 지형 전용).
   * 있으면 크기·발밑·놓는 곳·쓰임·3/4 영수증을 여기서 읽는다(공방의 옛 `hand:`·`foot:` 태그보다 우선). src/project/objectSpec.ts
   */
  spec?: ObjectSpecV1;
  learnedFrom: StructureKitLearnedFrom;
  createdAt?: string;
}

/**
 * 구조 킷은 section(저작 영역을 그대로 굳힌 행렬)뿐이다. 옛 파라메트릭 집 킷
 * (kind:"house", houseKitId+wings)은 제거됐다 — 집 외장은 author_house 정본이 담당한다.
 * 구 저장 데이터에 house 레코드가 남아 있을 수 있으나 런타임은 인터트로 취급한다
 * (카탈로그 등록·래스터화 대상이 아니다).
 */
export type StructureKitDef = SectionStructureKitDef;

/** Editor-facing chipset classification. Omitted legacy records are inferred conservatively. */
export type TilesetKind = "rpg2k" | "custom";

/** 재료 슬롯 하나의 사용자 지정 값. 슬롯 id 목록은 editor/operators/materialSlots.ts 가 소유한다. */
export interface MaterialSlotOverride {
  tiles: number[];
  /** 세로 2칸 원자(수관/밑동)일 때의 상·하 타일. */
  pair?: { top: number; bottom: number };
  layer?: "lower" | "upper";
  passage?: "passable" | "solid";
}

export type SlideRule = "up" | "down" | "left" | "right" | "ice" | "stop";

export interface TilesetDef {
  /** 용도별 MD와 이미지. 미작성 레거시 프로젝트에는 필드를 만들지 않는다. */
  referenceDocuments?: import("../tilesetReferences").TilesetReferenceCategory[];
  /** 파생 아틀라스가 원본 칩셋의 문서를 공유할 때. 한 단계 참조만 허용. */
  referenceSourceTilesetId?: string;
  /**
   * 사용자가 올린 RPG Maker MV/MZ 팩 원본을 프리셋(src/project/rpgmakerMv/packs)대로 구운 타일셋(2026-09-24).
   * 통행·레이어·이름표를 프리셋이 정하므로 16px RM2k3 자동 보정(ensureTilesetHarnesses)에서 뺀다.
   */
  mvPack?: {
    presetId: string;
    version: number;
    /** 창 난 외벽 칸 → 같은 모양의 창 없는 외벽 칸. 문·간판·차양을 찍을 때 밑 창이 비쳐 보이지 않게 바꾼다. */
    plainWalls?: Record<string, number>;
  };
  /**
   * 방 짓기 역할표(2026-10-07) — 이 칩셋에서 바닥·벽면·천장·가구가 어느 칸인지와 까는 규칙.
   * build_hand_interior_room 은 칩셋 id 가 아니라 이것을 읽으므로, 스토어로 받아 id 가 바뀐 사본에서도 방을 지을 수 있다.
   * builtin = 편집기가 들고 있는 번들 사양 이름(atlas_biome_interior · jp_city), spec = 사양 통째(HandInteriorSpec 모양 — 번들 밖 칩셋).
   */
  roomKit?: { builtin?: string; spec?: unknown };
  /**
   * 칩셋 계열(그림체 묶음, 2026-09-25). 같은 계열끼리는 조수가 말없이 바꿔도 되고, 다른 계열로 가려면
   * 사용자 승인이 필요하다(`src/project/tilesetFamily.ts`). 없으면 원본·번들 이름에서 추정한다.
   */
  family?: string;
  id: TilesetId;
  name: string;
  image: AssetRef;
  /** RPG 2000/2003 480-chip layout, or an arbitrary rectangular custom atlas. */
  kind?: TilesetKind;
  tileSize: number;
  tilesPerRow: number;
  count: number;
  passability: PassFlag[];
  /**
   * 한 방향 턱(ledge). 타일 인덱스(문자열) → 뛰어내릴 수 있는 방향. 그 방향으로 턱 칸에 들어서면
   * 주인공이 2칸 뛰어 넘고, 다른 방향으로는 막힌다. 생략 = 턱 없음(기존 동작).
   */
  ledgeDirections?: Record<string, "up" | "down" | "left" | "right">;
  /**
   * 미끄러지는 바닥(포켓몬 회전 화살표·얼음). 타일 인덱스(문자열) → 규칙.
   * 방향(up/down/left/right) 칸에 서면 그 방향으로, `ice` 칸에 서면 들어온 방향 그대로 다음 칸으로 저절로 미끄러지고,
   * `stop` 칸이나 막힌 칸 앞에서 멈춘다. 생략 = 미끄러짐 없음(기존 동작). 판정은 `@/project/slideTiles`.
   */
  slideTiles?: Record<string, SlideRule>;
  /**
   * 서브타일("pixel") 이동 전용 타일별 세부 충돌 형상 오버라이드. 타일 번호(문자열) → 형상 코드.
   * 생략된 타일은 런타임이 통행표(O/X/★)와 픽셀 알파 실루엣에서 비파괴 추론해 WeakMap 에 캐시한다.
   */
  collisionShapes?: Record<string, TileCollisionShapeCode>;
  /**
   * 카운터 속성(RPG Maker 「카운터」, 2026-10-22). 타일 번호 목록. 주인공 정면 칸이 이 타일이면 조사 버튼이
   * 그 너머(최대 두 칸 연속 카운터를 넘어) 칸의 이벤트에 닿는다 — 카운터 뒤 상점 주인, 식탁 건너편 사람.
   * 통행과 별개다. undefined = 시드 전(번들 칩셋은 이름표에서 시드), [] = 없음. 판정은 `@/project/counterTiles`.
   */
  counterTiles?: number[];
  priority: ("lower" | "upper")[];
  terrain: number[];
  // 타일 이식 목록. 렌더는 베이크(캔버스 합성)로 처리 — tileGrafts.ts / tilesetImage.ts 참고.
  tileGrafts?: TileGraft[];
  /**
   * 이 게임이 고른 겉모습(2026-11-12) — 번들 겉모습 그림판(textureKey)에서 갈래마다 하나. 칸 번호·통행·오토타일·킷은 그대로 두고
   * 그릴 때만 그 칸의 그림을 겉모습 그림으로 겹친다(assets/tilesetLooks.ts → activeTileGrafts). 없으면 원래 그림.
   */
  look?: TilesetLook;
  tileMeta?: TileAiMetadata[];
  tileGroups?: TileGroupMetadata[];
  palettePresets?: PalettePreset[];
  suppressedHarnessGroupIds?: string[];
  transparentColor?: string;
  /**
   * 재료 슬롯 오버라이드(2026-09-01). 지형 오퍼레이터가 쓰는 재료를 사람이 보드에서 고친 값.
   * 비워 두면 승인 어휘(tileGroups)에서 매번 유도한다 — 저장은 "사람이 고친 것" 만 한다.
   * 해석기: editor/operators/materialSlots.ts
   */
  materialSlots?: Partial<Record<string, MaterialSlotOverride>>;
  // 범용 오토타일(지형 자동 연결) 그룹 정의. 없으면 내장 기본 그룹(흙길/모래)을 사용한다.
  autotileGroups?: AutotileGroup[];
  // 타일 애니메이션 스트립: baseTile 부터 가로로 frames 개 연속 프레임을 fps 로 재생.
  // (커스텀 타일셋 물 등 — 기본 칩셋의 CHIPSET_ANIMATION_STRIPS 상수를 데이터로 일반화)
  // 업로드 타일셋은 preload 때 원본·프레임·애니메이션을 등록하며, 편집기와 플레이어가
  // 동일한 animationStrips 키를 사용한다. 번들 타일셋은 기존 내장 스트립 규칙을 따른다.
  animationStrips?: TilesetAnimationStrip[];
  // v3 시공 문법 프로파일(2026-07-07). 생략 시 "rm-type"(RM2003 combined_town 규약).
  // 프리미티브 전개는 프로파일 레지스트리(grammarProfiles.ts) 디스패치.
  grammarProfile?: string;
  // 유저 붓질에서 학습된 구조 킷(조용한 제안 → [등록]). 직렬화 왕복에 안전하도록 optional.
  structureKits?: StructureKitDef[];
  /**
   * 이 타일셋의 방 종류. undefined 는 아직 시드 전(실내 칩셋은 하네스가 기본 7종을 심는다).
   * 빈 배열은 사용자가 지운 상태 — 다시 시드하지 않는다.
   */
  interiorRoomKinds?: InteriorRoomKindRecord[];
  /**
   * 개념 꾸러미(시설→장소→물건→칩). undefined 는 아직 시드 전.
   * 빈 배열은 사용자가 지운 상태 — 다시 시드하지 않는다.
   */
  scratchConceptBundles?: ConceptBundleRecord[];
}

// 이웃 판정 범위: 4방향(상하좌우) 또는 8방향(대각 포함).
export type AutotileNeighborhood = 4 | 8;

// 타일셋 타일 애니메이션 스트립 정의(가로 연속 프레임 또는 baseTile + tailTile 꼬리 연속 프레임). TilesetDef.animationStrips 참조.
export interface TilesetAnimationStrip {
  baseTile: number;
  /** 생략 시 baseTile..baseTile+frames-1 연속, 지정 시 0번 프레임=baseTile, 1..frames-1번 프레임=tailTile..tailTile+frames-2. */
  tailTile?: number;
  frames: number;
  fps: number;
}

// 하나의 지형 패밀리를 이웃 연결 상태에 따라 자동으로 변형 타일로 바꾸는 정의.
export interface AutotileGroup {
  id: string;
  name: string;
  // 이웃 판정 범위. 생략 시 4방향.
  neighborhood?: AutotileNeighborhood;
  // 이 그룹에 속하여 자동 변형 대상이 되는 타일 인덱스 목록.
  memberTileIds: number[];
  // 연결된 이웃으로 간주할 타일 목록. 생략 시 memberTileIds 사용(예: 모래는 물까지 포함).
  connectTileIds?: number[];
  // 지정 시 이 목록에 든 타일을 만나는 방향만 끊긴(가장자리) 것으로 판정한다.
  // 예: 보도·연석(mc-sidewalk-curb)은 차도·아스팔트(1~6, 77~92)를 만나는 방향에만 연석을 세우고, 잔디·광장 등 일반 땅과는 평평한 보도로 유지한다.
  borderTileIds?: number[];
  // 이 타일을 편집(칠/채우기/지우기)했을 때 그룹 재계산을 유발하는 타일 목록.
  // 생략 시 connectTileIds ?? memberTileIds 사용.
  triggerTileIds?: number[];
  // 이웃 비트마스크(10진수 문자열) → 배치할 타일 인덱스 매핑.
  variantMap: Record<string, number>;
  // 8방향 이웃이 모두 이어진 속 칸의 깊이별 대체 타일(모두 memberTileIds 에도 든다).
  // [0] 2칸 안에 이어지지 않은 칸이 있는 속, [1] 그보다 깊은 속. 칠하는 도구가 칸 위치 해시로 고른다
  // (autotileEngine.shadeAutotileInterior). 굽이숲 수관의 잎 채움(forestGrove.ts)이 쓴다.
  interiorVariants?: number[][];
  /**
   * 속 칸(mask=255) 변주 선택 모드. 생략/"grid" = 기존 4×4 주기 격자,
   * "hash" = StarCraft형 비주기 결정적 좌표 해시(cellHash(x,y))로 격자 반복감을 제거한다.
   */
  interiorMode?: "grid" | "hash";
  // 위치 위상 변형(2026-10-20 jp 숲 r3): 칸 그림이 이웃 마스크뿐 아니라 (x mod w, y mod h) 에도 달린다.
  // 여러 칸에 걸친 수관처럼 세계 좌표로 이어지는 그림을 오토타일로 칠하기 위한 것이다. maps[(y%h)*w + x%w] 는 8방 마스크(정규화된 47 키 또는 256 키) → 칸.
  // 키가 없으면 variantMap 으로 내려간다. 좌표를 모르는 호출(autotileVariantForMask 의 x,y 생략)도 variantMap 을 쓴다.
  phaseVariants?: { w: number; h: number; maps: Record<string, number>[] };
  // 나무 composer(2026-10-20 jp 숲 r4): 이 그룹은 1층 「숲 바닥」 표시이고, 칠하거나 지운 칸 둘레를
  // src/project/defaults/treeComposer.ts 가 나무 그림 조각으로 2~4층에 다시 짠다(칸마다 깊이 순 — 이웃 수관이 겹친다).
  composer?: TreeComposerDef;
  // 이웃을 세고 모양을 바꾸는 레이어. 생략 = lower(1층).
  // "lowerOverlay" 는 1층 바닥 위에 겹치는 투명 알파 엣지 47-blob 지형(2층 lowerOverlayTiles — 어떤 1층 바닥 위에도 이음새 없이 연결).
  // "upper" 는 3층 오브젝트/울타리/주차선/균열 투명 오토타일이다 — 아래층 지면을 지우지 않는다.
  layer?: "lower" | "lowerOverlay" | "upper";
  /** 외곽(outer)이 alpha=0 투명인 47-blob 오토타일 여부(O(N) 다중 지형 조합용). */
  alphaEdge?: boolean;
  /** 다중 지형 경계 우선순위(낮을수록 베이스, 높을수록 위에 겹침). */
  terrainPriority?: number;
  // 맵 가장자리 바깥을 이어진 이웃으로 본다. 둘 다 같은 뜻이다. edgeConnects 는 MZ 팩, outsideConnects 는 MV 팩 프리셋.
  edgeConnects?: boolean;
  outsideConnects?: boolean;
}

/** 나무 composer 정의(오토타일 그룹 composer). 규칙 원형 scripts/content/jp-city/forest/forest_r4_compose.py anchor_at·cell_stack. */
export interface TreeComposerSprite {
  name: string;
  shape: string;          // T4 · T3 · T2 …
  dark: boolean;          // 숲 속(줄기 바로 아래도 숲) 나무용 그늘판
  w: number;
  h: number;
  tiles: number[];        // w*h, 행 우선, -1 = 투명 칸
  cover: number[];        // 칸마다 불투명 비율(0~100)
}
export interface TreeComposerDef {
  kind: "trees";
  version: number;
  layers: number[];                       // 칸마다 앞에서부터 놓는 층(예: [4, 3, 2])
  rowStep: number;                        // 밑동 줄 간격(짝수 줄 + 숲 남쪽 끝 줄)
  colStep: number;                        // 줄 안 밑동 간격
  skip: number;                           // 밑동을 비우는 비율
  shapeOrder: string[];                   // 모양 순서(첫째 우선 · 둘째 우선 · 셋째 우선 경계는 shapeOdds)
  shapeOdds: number[];
  trunkCols: Record<string, number[]>;    // 모양별 줄기 열(그림 왼쪽 기준)
  overhangOnGroups?: string[];            // 수관이 숲 밖으로 넘쳐도 되는 1층 오토타일 그룹(잔디) — 사람이 읽는 이름
  overhangOnTiles: number[];              // 굽기가 위 그룹 멤버 + 제 숲 바닥으로 풀어 둔 칸 번호(엔진은 이것만 본다)
  sprites: TreeComposerSprite[];
  ground?: TreeComposerGround;            // r6 접지(없으면 땅 그늘 없이 나무만)
}
/**
 * 땅 그늘(r6 접지, scripts/content/jp-city/forest/forest_r6_ground.py). 나무 그림이 덮은 칸(그늘 덮개)에서 그늘 코드를 만든다 —
 * 비트 k = 칸 (x+shadeBits[k][0], y+shadeBits[k][1]) 이 덮개인가. 숲 칸의 1층은 floorTiles[code], 숲 밖 잔디 칸(apronBases)의
 * apronLayer 층은 apronTiles[baseIndex*64 + code](-1 = 그늘 없음). 그 칸의 나무는 apronLayer 를 비워 둔다.
 */
export interface TreeComposerGround {
  shadeBits: number[][];
  shadeCover: number;                     // 이만큼(%) 넘게 덮은 그림 칸이 덮개
  shadeCoverBase: number;                 // 맨 아랫줄(줄기·뿌리) 칸은 이만큼만 덮어도 덮개
  shadeRows?: number;                     // 그림 맨 아래 몇 줄만 덮개로 센다(생략 = 전부)
  floorTiles: number[];
  apronLayer: number;
  apronBases: number[];
  apronTiles: number[];
}

export interface SpriteDef {
  id: string;
  image: AssetRef;
  frames: number;
  frameWidth: number;
  frameHeight: number;
  /** Pixel coordinate of the ground/contact point inside one frame; defaults to bottom-center. */
  anchor?: { readonly x: number; readonly y: number };
}

export interface UploadedAssetRef {
  readonly sha256: string;
  readonly mime: string;
  readonly bytes: number;
  readonly extension: string;
}

export interface UploadedAsset {
  id: string;
  name: string;
  kind: "tileset" | "sprite" | ResourceKind;
  /** 내용 주소 참조. 있는 자산은 dataUrl 을 쓰지 않는다(미디어 분리, P3). */
  ref?: UploadedAssetRef;
  dataUrl?: string;
  meta: {
    tileSize?: number;
    frames?: number;
    frameWidth?: number;
    frameHeight?: number;
    /** Uploaded charset gait cadence; omitted retains the legacy 80ms walk frames. */
    walkFrameMs?: number;
    width?: number;
    height?: number;
    transparentColor?: string;
    /** AI 조수가 author_interactive_prop 으로 생성한 5프레임 상호작용 오브젝트 메타데이터. */
    interactiveProp?: Record<string, unknown>;
    /**
     * 얼굴 시트 지연 절단 표식. 시트를 낱장 id 로 등록한 시점에는 아직 픽셀이 시트
     * 그대로라, 로드 직후 `repairUploadedFacesetSheets` 가 이 두 값을 보고 canvas 로
     * 해당 칸만 잘라 넣은 뒤 표식을 지운다. 붙이는 쪽은 마이그레이션과 upsert_resource.
     */
    sheetCell?: number;
    sheetSourceId?: string;
    /** 업로드·생성 초상화의 원본 시선 방향("left"|"right"). 설정하면 대화창 반대 자리에서 자동으로 안쪽(상대)을 보게 거울 반전한다. */
    nativeGaze?: "left" | "right";
    /**
     * 에디터 「도트 몬스터 공방」·author_enemy_pixel_sheet 가 만든 retro2003 9칸 전투 시트(src/assets/pixelEnemySheets.ts).
     * 이 자산(한 칸 초상)과 같은 id 의 적은 sheetResourceId 의 3×3 시트로 전투·미리보기에서 움직인다.
     */
    pixelEnemySheet?: UploadedPixelEnemySheetMeta;
  };
  /** 에셋 스토어에서 넣은 에셋의 출처. 게임 크레딧이 여기서 만들어진다(src/assetStore/pack.ts storeCredits). */
  origin?: import("../../assetStore/format").StoreAssetOrigin;
  /**
   * AI 가 만든 자산이면 만든 경로(예: "workshop", "image-generation", "original-music").
   * 스토어에 올릴 때 「AI 생성」 표시를 끌 수 없게 한다(src/assetStore/pack.ts aiMadeAssets).
   */
  generatedBy?: string;
}

/** 프로젝트 저작 적 도트 시트 계약(번들 PIXEL_ENEMY_SHEETS 항목과 같은 뜻). */
export interface UploadedPixelEnemySheetMeta {
  /** 전투 도트 시트 PNG(3×3 또는 4×4) 를 담은 uploaded 자산 id. */
  sheetResourceId: string;
  cell: 48 | 64 | 96 | 128 | 192 | 256;
  motion: "hop" | "swoop" | "stomp" | "dash" | "float" | "shoot" | "breath";
  idleFrameMs: number;
  skillCell?: true;
  /** 미리보기 스킬 시연에 쓰는 번들 몬스터 스킬 묶음(RETRO_MONSTER_SKILLSETS 키). */
  skillSlug?: string;
  /** 생성 인자(공방 대화상자를 다시 열 때 채운다). */
  recipe?: Record<string, unknown>;
  /** 칸 배치. 생략 = 3x3(9칸, 시트 3cell×3cell). 4x4 = 16칸(4cell×4cell), 5x4 = 20칸(5cell×4cell, 5열 4행) — src/assets/pixelEnemySheets.ts PIXEL_ENEMY_CELL_INDEX. */
  grid?: "3x3" | "4x4" | "5x4";
  /** 4x4·5x4 시트에서 비워 둔(완전 투명) 확장 칸 번호 — 4x4 는 9~14, 5x4 는 9~19. 런타임이 대신 칸으로 물린다. */
  missingCells?: number[];
}

export interface AssetSet {
  sprites: Record<string, SpriteDef>;
  uploaded: Record<string, UploadedAsset>;
}

export interface SwitchDef {
  id: string;
  name: string;
}

export interface VariableDef {
  id: string;
  name: string;
}

export interface Terms {
  attack?: string;
  skill?: string;
  item?: string;
  capture?: string;
  /** 방어 커맨드 라벨. 예전에는 하드코딩 "방어" 라, attack/skill/item 만 영어로
   *  덮은 프로젝트가 "Attack / Skill / Item / 방어 / 도주" 로 섞여 보였다. */
  defend?: string;
  /** 도주 커맨드 라벨. defend 와 같은 이유로 용어에 편입한다. */
  escape?: string;
  /** 전투에서 이겼을 때 화면 가운데 뜨는 큰 띠(기본 「승리!」). 에메랄드 화면에는 띠가 없다. */
  battleVictory?: string;
  /**
   * 명령을 고를 차례의 질문 줄(기본 「{name은} 무엇을 할까?」).
   * `{name}` = 이름 그대로, `{name은}`·`{name이}`·`{name을}` = 받침에 맞춘 조사(은/는·이/가·을/를)를 붙인 이름.
   * 포켓몬 화면에서는 이름 자리표시자 바로 뒤 첫 빈칸이 줄바꿈이 된다.
   */
  battleCommandPrompt?: string;
  back?: string;
  target?: string;
  shopGreeting?: string;
  shopBuy?: string;
  shopSell?: string;
  shopCancel?: string;
  shopSellPrompt?: string;
  innTitle?: string;
  yes?: string;
  no?: string;
  notEnoughGold?: string;
  gold?: string;
  goldPrefix?: string;
  level?: string;
  hp?: string;
  mp?: string;
}

/**
 * 다중 타일 캐릭터의 **몸 사각**(타일 단위). 두 축 모두 1 이상이다.
 * 앵커는 **발밑** — (x,y) 가 몸 사각 하단 행의 칸이다:
 *
 *   left = x − ⌊(width−1)/2⌋      top = y − (height−1)      bottom = y
 *
 * 짝수 폭에서 "왼쪽으로 치우친다" 는 **앵커가 몸 사각 중심의 왼쪽에 있다**는 뜻이다.
 * 몸 사각이 왼쪽으로 뻗는다는 뜻이 아니다 — 폭 2 는 left = x 라 앵커가 왼쪽 끝이고
 * 사각은 오른쪽으로 자란다.
 *
 * 이 사각이 지배하는 것: 조사·접촉 발동, 전투 히트, 점유, 렌더 중앙, depth, 편집 클릭.
 * **통행 차단은 이 사각이 아니다** — `EventPage.passRows` 가 하단 일부만 막는다
 * (2차 스펙 §1). 1차에서는 이 타입이 충돌 사각이었고 2차에서 의미가 뒤집혔다.
 *
 * ⚠ project/spatialPlacements.ts 의 SpatialFootprint 와 다른 타입이다.
 * 저쪽은 (x,y) 가 좌상단이고 우·하로 전개한다. 섞으면 좌표가 어긋난다.
 */
export interface CharacterFootprint {
  readonly width: number;
  readonly height: number;
}

/** 타일 좌표 사각형. 네 값 모두 포함(inclusive). */
export interface FootprintRect {
  readonly left: number;
  readonly right: number;
  readonly top: number;
  readonly bottom: number;
}

export const SCHEMA_VERSION = 4 as const;
