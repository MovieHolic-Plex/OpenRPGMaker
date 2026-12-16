/**
 * OPRN Multi-Engine Opening System — Single Source of Truth.
 *
 * Defines the 5 Core Opening Engines (4 WebGL 3D/2.5D Pro engines + the 2D 60-technique / 14-archetype
 * timeline engine), genre-based automatic routing, bundled real-OPRN HD-2D sprite catalog, and strict
 * validation for declarative `OpeningAnimatic.engine3d` specs authored by AI assistants or editors.
 */

export const OPENING_ENGINE_IDS = [
  "hd2d-diorama",
  "2d-animatic",
  "ps1-retro-3d",
  "pixelated-3d",
  "voxel-baked-ao",
] as const;
export type OpeningEngineId = (typeof OPENING_ENGINE_IDS)[number];

export const OPENING_3D_ENGINE_KINDS = [
  "hd2d-diorama",
  "depth-mesh-25d",
  "ps1-retro-3d",
  "pixelated-3d",
  "voxel-baked-ao",
] as const;
export type Opening3DEngineKind = (typeof OPENING_3D_ENGINE_KINDS)[number];

export interface OpeningEngineDescriptor {
  readonly id: OpeningEngineId;
  readonly label: string;
  readonly summary: string;
  readonly tool: "compose_3d_opening" | "compose_opening";
  readonly engine3dKind?: Opening3DEngineKind;
  readonly bestFor: readonly string[];
  readonly highlights: readonly string[];
}

export const OPENING_ENGINE_CATALOG: readonly OpeningEngineDescriptor[] = [
  {
    id: "hd2d-diorama",
    label: "HD-2D 디오라마 Pro",
    summary: "실제 OPRN 도트 건물·나무·소품·FantasyPeople 캐릭터를 3D 지형·실시간 새벽→골든아워 일출·프레넬 수면 반사·원형 보케 DoF로 연출한다.",
    tool: "compose_3d_opening",
    engine3dKind: "hd2d-diorama",
    bestFor: ["정통 JRPG", "중세·판타지", "항구·마을 서사", "동양풍 마을", "파티 모험"],
    highlights: ["실제 OPRN 에셋 직결", "페더링 자갈길", "프레넬 수면 반사", "3D 박공 지붕·발광 창문", "실시간 일출 + 보케 DoF"],
  },
  {
    id: "2d-animatic",
    label: "2D 60기법 + 클린 도트 CG (+ Depth-Anything-V2)",
    summary: "14종 2D 연출 양식과 60기법 모션그래픽(셔터 와이프·만화 분할·전술지도·CRT·리빙스틸)을 조합하며, 필요 시 depth-mesh-25d 3D 깊이 메쉬로 입체 패럴랙스를 더한다.",
    tool: "compose_opening",
    engine3dKind: "depth-mesh-25d",
    bestFor: ["비주얼노벨·연애", "추리·미스터리", "스토리 중시 RPG", "일러스트 중심", "항해·감성 드라마"],
    highlights: ["14종 2D 양식", "60종 연출 블록", "클린 도트 CG", "Depth-Anything-V2 3D 메쉬 옵션", "전 해상도 자동 맞춤"],
  },
  {
    id: "ps1-retro-3d",
    label: "PS1 / PSX 레트로 3D Pro",
    summary: "진정 WebGL Affine UV 매핑·버텍스 Gouraud 셰이딩·정수 그리드 버텍스 스냅·절제된 5-bit Bayer(320×180)·모노레일/사이버 타워/모노리스로 시그널리스·FF7풍 오프닝을 만든다.",
    tool: "compose_3d_opening",
    engine3dKind: "ps1-retro-3d",
    bestFor: ["사이버펑크", "SF 느와르", "서바이벌 호러", "디스토피아", "레트로 PS1 메카"],
    highlights: ["진정 Affine UV 왜곡", "Per-Vertex Gouraud", "정수 그리드 버텍스 스냅", "5-bit Bayer 320×180", "네온 모노레일·PSX HUD"],
  },
  {
    id: "pixelated-3d",
    label: "RenderPixelatedPass 3D Pro (t3ssel8r)",
    summary: "텍스처드 320×180 RenderPixelatedPass·카메라 텍셀 스냅·프레넬 등대 광선·비공정 비행·노멀/깊이 윤곽선으로 젤다/포켓몬풍 픽셀 3D 탐험 오프닝을 만든다.",
    tool: "compose_3d_opening",
    engine3dKind: "pixelated-3d",
    bestFor: ["오픈월드 모험", "해양·군도 탐험", "액션 어드벤처", "몬스터 수집", "등대·비공정 판타지"],
    highlights: ["320×180 RenderPixelatedPass", "카메라 텍셀 스냅", "프레넬 등대 광선", "비공정 비행", "노멀+깊이 윤곽선"],
  },
  {
    id: "voxel-baked-ao",
    label: "Ultra-HD 마이크로 복셀 Pro v2",
    summary: "체적 8배 초고밀도 마이크로 복셀(VOX=0.25)·면별 베벨 하이라이트·4단계 Baked Corner AO·분리 Emissive 창문 블룸·1.5× SSAA·4K 그림자로 매지카복셀급 미니어처 디오라마를 만든다.",
    tool: "compose_3d_opening",
    engine3dKind: "voxel-baked-ao",
    bestFor: ["동화·부유섬 판타지", "미니어처 디오라마", "신사·동양 판타지", "택틱스·SRPG", "복셀 월드"],
    highlights: ["체적 8배 마이크로 복셀", "면별 베벨 하이라이트", "4단계 Baked Corner AO", "1.5× SSAA + 4K 섀도우", "하늘빛 바운스 GI·벚꽃잎"],
  },
];

export const OPENING_2D_ARCHETYPES = [
  { id: "diorama", label: "패럴랙스 디오라마" },
  { id: "before-after", label: "전/후 대비 스플릿" },
  { id: "living-still", label: "리빙 스틸 (시네마그래프)" },
  { id: "split-panels", label: "만화/웹툰 분할 패널" },
  { id: "kinetic-beat", label: "키네틱 비트컷" },
  { id: "match-cut", label: "매치컷 시퀀스 (map-tour)" },
  { id: "tactical-map", label: "전술/세계지도 작전도" },
  { id: "stained-glass", label: "스테인드글라스 벽화" },
  { id: "crt-terminal", label: "CRT 터미널 부팅" },
  { id: "long-march", label: "횡스크롤 긴 행군" },
  { id: "shadow-puppet", label: "그림자 인형극" },
  { id: "sketchbook", label: "스케치북 드로잉" },
  { id: "popup-collage", label: "팝업북 콜라주" },
  { id: "poem-drop", label: "시적 여백 타이포" },
] as const;

export type OpeningDirectingFormat =
  | "3d-spatial"
  | "25d-depth-mesh"
  | "2d-thematic-motion"
  | "2d-editorial-op"
  | "2d-custom-composite"
  | "in-map-stage"
  | "interactive-storybook"
  | "match-cut-hybrid"
  | "retro-pixel-grid";

export interface OpeningDirectingApproach {
  readonly id: OpeningDirectingFormat;
  readonly label: string;
  readonly tool:
    | "compose_3d_opening"
    | "compose_opening"
    | "author_opening_stage"
    | "make_opening_storybook"
    | "create_opening_animatic_shot";
  readonly engine?: OpeningEngineId | "depth-mesh-25d";
  readonly templates?: readonly string[];
  readonly recipe: string;
}

export interface OpeningEngineRecommendation {
  readonly primary: OpeningEngineId;
  readonly alternatives: readonly OpeningEngineId[];
  readonly tool: "compose_3d_opening" | "compose_opening" | "author_opening_stage" | "make_opening_storybook";
  /** compose_3d_opening 내부 spec.engine 권장값(예: 'depth-mesh-25d'). */
  readonly specEngine?: "hd2d-diorama" | "depth-mesh-25d" | "ps1-retro-3d" | "pixelated-3d" | "voxel-baked-ao";
  readonly suggestedArchetypes?: readonly string[];
  readonly suggestedTemplates?: readonly string[];
  /** 한 가지 공식에 고정하지 않고 작품 호흡에 따라 선택할 수 있는 3~4가지 서로 다른 오프닝 연출 방식. */
  readonly approaches?: readonly OpeningDirectingApproach[];
  readonly reason: string;
}

const STAGE_APPROACH: OpeningDirectingApproach = {
  id: "in-map-stage",
  label: "인게임 실제 맵 라이브 무대 (In-Medias-Res)",
  tool: "author_opening_stage",
  recipe: "author_opening_stage{mapId, x, y, beats}로 실제 시작 장소에서 카메라 팬·인물 보행·이모트·날씨/조명 변화를 연출한 뒤 즉시 조작을 넘긴다(앞에 짧은 2D/3D 타이틀 1~2샷을 붙여 하이브리드로도 구성 가능).",
};

const STORYBOOK_APPROACH: OpeningDirectingApproach = {
  id: "interactive-storybook",
  label: "플레이어 넘김형 삽화 그림책 프롤로그",
  tool: "make_opening_storybook",
  templates: ["woodcut-fable", "storybook-turn", "stained-glass"],
  recipe: "make_opening_storybook(progression:'confirm', 4~7페이지)으로 전설·일기·사건 기록 삽화와 짧은 운문을 플레이어가 직접 넘기며 읽게 한다.",
};

const EDITORIAL_APPROACH: OpeningDirectingApproach = {
  id: "2d-editorial-op",
  label: "여백 에디토리얼 · 애니 리릭 OP",
  tool: "compose_opening",
  engine: "2d-animatic",
  templates: ["living-still", "poem-drop", "rainy-window", "blossom-breeze"],
  recipe: "compose_opening에서 letterbox:0, cameraFocus(피사체 시선 유도), editorialText(세로 명조/세리프 여백 타이포), titleStyle:'airy-serif'와 무언(沈黙) 호흡 컷을 조합한다.",
};

const CUSTOM_2D_APPROACH: OpeningDirectingApproach = {
  id: "2d-custom-composite",
  label: "백지 자유 합성 모션그래픽 (Custom Multi-Layer)",
  tool: "compose_opening",
  engine: "2d-animatic",
  templates: ["custom", "split-panels", "kinetic-beat"],
  recipe: "compose_opening의 template:'custom' + layers[](clip 분할 마스크, path 점진 선화/균열/궤적, paper 질감, Mode-7 ground, particles/glow)로 고유 시각 은유를 직접 작곡한다.",
};

/** Deterministic genre/setting/mood router across all 5 Core Opening Engines + multi-paradigm directing approaches. */
export function recommendOpeningEngine(input: {
  readonly genre?: string;
  readonly setting?: string;
  readonly mood?: string;
  readonly stylePreference?: string;
}): OpeningEngineRecommendation {
  const pref = (input.stylePreference ?? "").toLowerCase();
  const text = [input.genre, input.setting, input.mood, input.stylePreference].filter(Boolean).join(" ").toLowerCase();

  // 1. Explicit user style / format preference wins immediately.
  // Note: JS RegExp `\b` is ASCII-only, so Korean keywords stay outside `\b...\b`.
  if (/(\b(?:ps1|psx|play\s*station|affine|gouraud|signalis)\b|시그널리스)/iu.test(text)) {
    return {
      primary: "ps1-retro-3d",
      specEngine: "ps1-retro-3d",
      alternatives: ["2d-animatic", "pixelated-3d"],
      tool: "compose_3d_opening",
      suggestedArchetypes: ["crt-terminal", "venetian-noir", "split-panels"],
      approaches: [
        { id: "3d-spatial", label: "PS1/PSX 어파인 3D 시네마", tool: "compose_3d_opening", engine: "ps1-retro-3d", recipe: "compose_3d_opening(engine:'ps1-retro-3d')로 로우폴리 구조물·네온 안개·버텍스 스냅 카메라 무빙 구성." },
        { id: "2d-thematic-motion", label: "CRT 터미널 · 느와르 분할 컷", tool: "compose_opening", engine: "2d-animatic", templates: ["crt-terminal", "cctv-quad", "venetian-noir"], recipe: "compose_opening으로 다이아제틱 부팅 화면 → CCTV/블라인드 느와르 컷 → 글리치 타이틀 연결." },
        STAGE_APPROACH,
      ],
      reason: "PS1/PSX 레트로 3D 스타일이 명시되어 진정 Affine UV·Gouraud 엔진을 선택했습니다.",
    };
  }
  if (/(\b(?:voxel|magicavoxel|floating\s*island)\b|복셀|매지카|미니어처|부유섬|하늘섬)/iu.test(text)) {
    return {
      primary: "voxel-baked-ao",
      specEngine: "voxel-baked-ao",
      alternatives: ["hd2d-diorama", "pixelated-3d"],
      tool: "compose_3d_opening",
      approaches: [
        { id: "3d-spatial", label: "마이크로 복셀 디오라마 투어", tool: "compose_3d_opening", engine: "voxel-baked-ao", recipe: "compose_3d_opening(engine:'voxel-baked-ao')로 부유섬·폭포·풍차·비공정 미니어처 월드를 입체 조망." },
        STORYBOOK_APPROACH,
        STAGE_APPROACH,
      ],
      reason: "복셀·미니어처·부유섬 컨셉에 Ultra-HD 마이크로 복셀(Baked AO + 베벨) 엔진이 가장 잘 어울립니다.",
    };
  }
  if (/(\b(?:hd-?2d|octopath|diorama)\b|옥토패스|디오라마)/iu.test(text)) {
    return {
      primary: "hd2d-diorama",
      specEngine: "hd2d-diorama",
      alternatives: ["2d-animatic", "voxel-baked-ao"],
      tool: "compose_3d_opening",
      approaches: [
        { id: "3d-spatial", label: "HD-2D 일출 디오라마", tool: "compose_3d_opening", engine: "hd2d-diorama", recipe: "compose_3d_opening(engine:'hd2d-diorama')로 OPRN 건물·수면 반사·보케 DoF·배우 산책 구성." },
        { id: "match-cut-hybrid", label: "2D 디오라마 + 실제 맵 매치컷", tool: "compose_opening", engine: "2d-animatic", templates: ["diorama", "map-tour"], recipe: "compose_opening(diorama → map-tour matchCut:true) 직후 author_opening_stage로 인계." },
        STAGE_APPROACH,
      ],
      reason: "HD-2D 디오라마 스타일이 명시되어 실제 OPRN 에셋 기반 HD-2D Pro 엔진을 선택했습니다.",
    };
  }
  if (/(\b(?:t3ssel8r|pixelated\s*3d|pixel\s*3d|renderpixelatedpass)\b|픽셀\s*3d)/iu.test(text)) {
    return {
      primary: "pixelated-3d",
      specEngine: "pixelated-3d",
      alternatives: ["hd2d-diorama", "voxel-baked-ao"],
      tool: "compose_3d_opening",
      approaches: [
        { id: "3d-spatial", label: "320×180 픽셀 3D 카메라 스윕", tool: "compose_3d_opening", engine: "pixelated-3d", recipe: "compose_3d_opening(engine:'pixelated-3d')로 등대·해안 절벽·비공정 3D 픽셀 공간 연출." },
        CUSTOM_2D_APPROACH,
        STAGE_APPROACH,
      ],
      reason: "픽셀 3D 스타일이 명시되어 RenderPixelatedPass + 텍셀 스냅 엔진을 선택했습니다.",
    };
  }
  if (/(\b(?:depth-?mesh|2\.5d|parallax\s*mesh)\b|깊이\s*메쉬|깊이\s*맵|2\.5차원)/iu.test(text)) {
    return {
      primary: "2d-animatic",
      specEngine: "depth-mesh-25d",
      alternatives: ["hd2d-diorama", "pixelated-3d"],
      tool: "compose_3d_opening",
      suggestedArchetypes: ["diorama", "living-still", "before-after"],
      approaches: [
        { id: "25d-depth-mesh", label: "2.5D 깊이 메쉬 일러스트 시네마", tool: "compose_3d_opening", engine: "depth-mesh-25d", recipe: "전용 CG 2~3장을 생성해 compose_3d_opening(engine:'depth-mesh-25d')의 3D 변위 카메라·챕터 콜아웃으로 연출." },
        EDITORIAL_APPROACH,
        STAGE_APPROACH,
      ],
      reason: "2.5D Depth-Mesh 스타일이 선택되어 일러스트 깊이 변위 카메라 엔진(depth-mesh-25d)을 추천합니다.",
    };
  }
  if (/(\b(?:storybook|picture\s*book|undertale)\b|그림책|동화책|스토리북|언더테일|전래\s*동화|우화집)/iu.test(pref || text)) {
    return {
      primary: "2d-animatic",
      alternatives: ["voxel-baked-ao", "hd2d-diorama"],
      tool: "make_opening_storybook",
      suggestedArchetypes: ["sketchbook", "shadow-puppet", "stained-glass", "popup-collage"],
      suggestedTemplates: ["woodcut-fable", "storybook-turn", "stained-glass", "shadow-puppet"],
      approaches: [
        STORYBOOK_APPROACH,
        { id: "2d-thematic-motion", label: "목판화·그림자극 자동 애니메틱", tool: "compose_opening", engine: "2d-animatic", templates: ["woodcut-fable", "shadow-puppet", "storybook-turn"], recipe: "compose_opening의 양피지(paper) 질감과 목판화/그림자 인형극 템플릿으로 신화 도입 구성." },
        STAGE_APPROACH,
      ],
      reason: "전설·우화·그림책 호흡의 도입부에는 Enter로 한 장씩 넘기는 스토리북(make_opening_storybook) 또는 목판화/그림자극 2D 연출이 가장 몰입감이 높습니다.",
    };
  }
  if (/(\b(?:in-?game|live\s*stage|map\s*cutscene)\b|인게임\s*오프닝|맵\s*무대|실제\s*맵\s*컷신)/iu.test(pref)) {
    return {
      primary: "2d-animatic",
      alternatives: ["hd2d-diorama", "pixelated-3d"],
      tool: "author_opening_stage",
      suggestedArchetypes: ["match-cut", "kinetic-beat"],
      approaches: [STAGE_APPROACH, EDITORIAL_APPROACH, CUSTOM_2D_APPROACH],
      reason: "실제 맵 위 인물 연기와 카메라 동선으로 즉시 플레이로 이어지는 라이브 무대(author_opening_stage)를 선택했습니다.",
    };
  }

  // 2. Distinct cultural / thematic / structural genres that previously got collapsed into one bucket.
  if (/(사이버펑크|cyberpunk|느와르|noir|호러|horror|공포|디스토피아|dystopia|sci-?fi|메카|mecha|네온|neon|우주|orbital|살인|사건|수사국)/iu.test(text)) {
    return {
      primary: "ps1-retro-3d",
      specEngine: "ps1-retro-3d",
      alternatives: ["2d-animatic", "hd2d-diorama"],
      tool: "compose_3d_opening",
      suggestedArchetypes: ["crt-terminal", "split-panels", "kinetic-beat"],
      suggestedTemplates: ["crt-terminal", "cctv-quad", "venetian-noir", "evidence-board", "flashlight-cone", "warp-starfield"],
      approaches: [
        { id: "3d-spatial", label: "PS1/PSX 레트로 3D 공간 잠입", tool: "compose_3d_opening", engine: "ps1-retro-3d", recipe: "compose_3d_opening(engine:'ps1-retro-3d')로 네온 타워·모노레일·짙은 안개 속 저해상도 3D 카메라 추진." },
        { id: "2d-thematic-motion", label: "다이아제틱 CRT · 수사 보드 · 느와르 몽타주", tool: "compose_opening", engine: "2d-animatic", templates: ["crt-terminal", "evidence-board", "venetian-noir", "heartbeat-ecg"], recipe: "compose_opening으로 단말기 부팅/사건 파일 보드/손전등 시야 컷을 교차 편집." },
        STAGE_APPROACH,
      ],
      reason: "사이버펑크·SF 느와르·호러 분위기는 PS1/PSX 레트로 3D의 어파인 왜곡·네온 안개 또는 다이아제틱 CRT/수사 보드 2D 연출이 가장 강렬합니다.",
    };
  }
  if (/(동화|신사|벚꽃|풍차|srpg|택틱스|tactics|큐브|shrine|fairy|cozy|힐링|목장|농장)/iu.test(text)) {
    return {
      primary: "voxel-baked-ao",
      specEngine: "voxel-baked-ao",
      alternatives: ["hd2d-diorama", "pixelated-3d"],
      tool: "compose_3d_opening",
      suggestedArchetypes: ["popup-collage", "living-still", "sketchbook"],
      suggestedTemplates: ["blossom-breeze", "storybook-turn", "popup-collage", "season-cycle"],
      approaches: [
        { id: "3d-spatial", label: "마이크로 복셀 Baked-AO 디오라마", tool: "compose_3d_opening", engine: "voxel-baked-ao", recipe: "compose_3d_opening(engine:'voxel-baked-ao')로 따뜻한 베벨 조명과 미니어처 건축·자연을 훑는 오프닝." },
        EDITORIAL_APPROACH,
        STORYBOOK_APPROACH,
      ],
      reason: "동화·신사·택틱스·아기자기한 미니어처 세계관은 Ultra-HD 마이크로 복셀 Pro v2의 Baked AO와 발광 창문 연출(또는 수채 에디토리얼/그림책 도입)이 압도적입니다.",
    };
  }
  if (/(군도|섬|등대|바다|해양|비공정|탐험|모험|젤다|zelda|오픈월드|포켓몬|몬스터\s*수집|archipelago|lighthouse|island|airship|voyage)/iu.test(text)) {
    return {
      primary: "pixelated-3d",
      specEngine: "pixelated-3d",
      alternatives: ["hd2d-diorama", "voxel-baked-ao"],
      tool: "compose_3d_opening",
      suggestedArchetypes: ["long-march", "tactical-map", "diorama"],
      suggestedTemplates: ["ocean-voyage", "tactical-map", "constellation-draw", "party-lineup"],
      approaches: [
        { id: "3d-spatial", label: "320×180 픽셀 3D 항해·비공정 시네마", tool: "compose_3d_opening", engine: "pixelated-3d", recipe: "compose_3d_opening(engine:'pixelated-3d')로 절벽 등대·돛단배·비공정 모듈을 가로지르는 활공 카메라." },
        { id: "2d-thematic-motion", label: "항해도 경로 드로잉 + 파티 라인업", tool: "compose_opening", engine: "2d-animatic", templates: ["tactical-map", "ocean-voyage", "party-lineup"], recipe: "compose_opening으로 고지도 항로 선화(path drawMs) → 파도 항해 → 동료 실루엣 라인업 구성." },
        STAGE_APPROACH,
      ],
      reason: "해양·군도·등대·비공정 탐험 모험 장르는 RenderPixelatedPass 3D의 320×180 픽셀 3D 공간감이 가장 생동감 있습니다.",
    };
  }
  if (/(비주얼\s*노벨|visual\s*novel|연애|로맨스|romance|추리|미스터리|mystery|현대\s*일상|학원|편의점|드라마|일러스트|만화|웹툰|서사\s*중심)/iu.test(text)) {
    return {
      primary: "2d-animatic",
      alternatives: ["hd2d-diorama", "ps1-retro-3d"],
      tool: "compose_opening",
      suggestedArchetypes: ["living-still", "split-panels", "before-after", "poem-drop"],
      suggestedTemplates: ["living-still", "polaroid-memory", "rainy-window", "split-panels", "train-window", "evidence-board"],
      approaches: [
        EDITORIAL_APPROACH,
        { id: "2d-thematic-motion", label: "만화 분할 컷 · 폴라로이드 기억 몽타주", tool: "compose_opening", engine: "2d-animatic", templates: ["split-panels", "polaroid-memory", "kinetic-beat", "map-tour"], recipe: "compose_opening의 BPM 비트 컷·인물 분할 패널·폴라로이드 스냅샷에서 시작 맵 매치컷으로 직결." },
        { id: "25d-depth-mesh", label: "2.5D 깊이 메쉬 키 비주얼", tool: "compose_3d_opening", engine: "depth-mesh-25d", recipe: "핵심 인물·장소 CG 2~3장을 compose_3d_opening(engine:'depth-mesh-25d')로 입체 패럴랙스 연출." },
      ],
      reason: "인물 감정·추리·연애·현대 일상 서사는 여백 에디토리얼 리릭 OP, 2D 60기법 분할 몽타주, 또는 depth-mesh-25d 입체 일러스트가 표정과 타이포 전달력이 가장 높습니다.",
    };
  }
  if (/(무림|무협|강호|문파|객잔|협객|검객|조선|사극|한양|궁궐|고려|선협|동양|수묵|산수|wuxia|murim|joseon|samurai|eastern)/iu.test(text)) {
    return {
      primary: "2d-animatic",
      alternatives: ["hd2d-diorama", "voxel-baked-ao"],
      tool: "compose_opening",
      suggestedArchetypes: ["living-still", "long-march", "before-after", "match-cut"],
      suggestedTemplates: ["sumi-ink-scroll", "ukiyo-waves", "sword-slash-reveal", "lantern-festival", "map-tour"],
      approaches: [
        { id: "2d-thematic-motion", label: "수묵 두루마리 · 검격 리빌 2D 연출", tool: "compose_opening", engine: "2d-animatic", templates: ["sumi-ink-scroll", "sword-slash-reveal", "lantern-festival", "map-tour"], recipe: "compose_opening에서 한지 질감(paper)·먹번짐 두루마리(sumi-ink-scroll)·검섬 리빌(sword-slash-reveal) 후 실제 맵으로 매치컷." },
        STAGE_APPROACH,
        { id: "25d-depth-mesh", label: "2.5D 동양 산수·고궁 깊이 메쉬", tool: "compose_3d_opening", engine: "depth-mesh-25d", recipe: "산수·누각·객잔 도트 CG를 생성해 compose_3d_opening(engine:'depth-mesh-25d')로 깊이감 있게 돌리 인." },
      ],
      reason: "무협·조선·동양 사극 세계관은 서양 항구 건물 위주의 고정 디오라마보다 수묵 두루마리·검격 리빌(sumi-ink-scroll/sword-slash-reveal) 또는 실제 사극 맵 라이브 무대(author_opening_stage)가 시대 고증에 훨씬 잘 맞습니다.",
    };
  }
  if (/(스팀펑크|steampunk|태엽|시계탑|증기|기관차|열차|연금술|기계\s*도시|공방\s*도시|clockwork|industrial|alchemy)/iu.test(text)) {
    return {
      primary: "pixelated-3d",
      specEngine: "pixelated-3d",
      alternatives: ["2d-animatic", "ps1-retro-3d"],
      tool: "compose_opening",
      suggestedArchetypes: ["diorama", "kinetic-beat", "tactical-map"],
      suggestedTemplates: ["clockwork-gears", "train-window", "alchemy-circle", "blueprint-spec", "vertical-ascent"],
      approaches: [
        { id: "2d-thematic-motion", label: "태엽 기어 · 청사진 도면 · 열차 차창 시퀀스", tool: "compose_opening", engine: "2d-animatic", templates: ["clockwork-gears", "blueprint-spec", "train-window", "alchemy-circle"], recipe: "compose_opening으로 맞물리는 태엽/설계 청사진 선화(path)와 증기 열차 차창 패럴랙스를 리듬감 있게 구성." },
        { id: "3d-spatial", label: "픽셀 3D 증기 비공정·탑 조망", tool: "compose_3d_opening", engine: "pixelated-3d", recipe: "compose_3d_opening(engine:'pixelated-3d')로 비행선·석조 탑·야간 등불을 픽셀 3D로 투어." },
        STAGE_APPROACH,
      ],
      reason: "스팀펑크·시계탑·연금술·열차 배경은 태엽 기어·청사진·열차 차창 모션그래픽(compose_opening)이나 픽셀 3D 조망이 기계적 질감을 선명하게 살립니다.",
    };
  }
  if (/(고딕|gothic|다크\s*판타지|dark\s*fantasy|성당|예언|타로|봉인|혈월|심연|저주|뱀파이어|마왕|멸망|폐허|신화|전설|시간\s*여행|회귀|타임\s*루프|기억의)/iu.test(text)) {
    return {
      primary: "2d-animatic",
      specEngine: "depth-mesh-25d",
      alternatives: ["ps1-retro-3d", "hd2d-diorama"],
      tool: "compose_3d_opening",
      suggestedArchetypes: ["stained-glass", "before-after", "shadow-puppet", "poem-drop"],
      suggestedTemplates: ["stained-glass", "tarot-spread", "blood-moon-eclipse", "before-after", "constellation-draw", "broken-mirror"],
      approaches: [
        { id: "25d-depth-mesh", label: "2.5D 깊이 메쉬 신화·다크 판타지 화폭", tool: "compose_3d_opening", engine: "depth-mesh-25d", recipe: "핵심 신화/폐허 도트 CG 2~3장을 compose_3d_opening(engine:'depth-mesh-25d')의 입체 변위와 챕터 타이포로 묵직하게 연출." },
        { id: "2d-thematic-motion", label: "스테인드글라스 · 타로 예언 · 평온→붕괴 대비", tool: "compose_opening", engine: "2d-animatic", templates: ["stained-glass", "tarot-spread", "before-after", "blood-moon-eclipse"], recipe: "compose_opening으로 성당 스테인드글라스 벽화 → 붕괴 전후 크로스모프(before-after) → 개기월식 타이틀." },
        STORYBOOK_APPROACH,
      ],
      reason: "다크 판타지·신화·예언·시간여행 서사는 2.5D 깊이 메쉬 화폭(depth-mesh-25d), 스테인드글라스/타로/붕괴 전후 대비(compose_opening), 또는 고서 벽화 스토리북(make_opening_storybook)이 서사적 무게감을 만듭니다.",
    };
  }
  if (/(전쟁|원정|군단|침공|왕국\s*전쟁|전선|작전|혁명|저항군|삼국|연대기|war|campaign|legion|rebellion|chronicle)/iu.test(text)) {
    return {
      primary: "2d-animatic",
      alternatives: ["hd2d-diorama", "voxel-baked-ao"],
      tool: "compose_opening",
      suggestedArchetypes: ["tactical-map", "long-march", "split-panels", "before-after"],
      suggestedTemplates: ["tactical-map", "long-march", "duotone-clash", "split-panels", "campfire-cosmos"],
      approaches: [
        { id: "2d-thematic-motion", label: "전술 작전지도 진군선 + 긴 행군 시퀀스", tool: "compose_opening", engine: "2d-animatic", templates: ["tactical-map", "long-march", "duotone-clash", "campfire-cosmos"], recipe: "compose_opening으로 대륙 전술지도 위 진군 경로 드로잉 → 실루엣 행군(long-march) → 진영 대립 컷 연출." },
        { id: "3d-spatial", label: "HD-2D 국경 요새·마을 새벽 전야", tool: "compose_3d_opening", engine: "hd2d-diorama", recipe: "compose_3d_opening(engine:'hd2d-diorama')로 전야의 마을과 성채 등불·경비병 순찰을 입체 연출." },
        STAGE_APPROACH,
      ],
      reason: "전쟁·원정·연대기 서사는 대륙 전술지도(tactical-map)와 횡스크롤 행군(long-march)·진영 대비 컷으로 판세를 먼저 보여 주는 연출이 가장 효과적입니다.",
    };
  }
  if (/(코미디|개그|일상\s*소동|주점|방탈출|감옥\s*탈출|지하감옥|밀실|촌극|시트콤|escape\s*room|comedy|slapstick)/iu.test(text)) {
    return {
      primary: "2d-animatic",
      alternatives: ["voxel-baked-ao", "hd2d-diorama"],
      tool: "author_opening_stage",
      suggestedArchetypes: ["match-cut", "popup-collage", "kinetic-beat"],
      suggestedTemplates: ["comic-impact", "wanted-bounty", "stage-curtain", "map-tour"],
      approaches: [
        STAGE_APPROACH,
        { id: "2d-thematic-motion", label: "무대 커튼 · 수배서 · 코믹 임팩트 오프닝", tool: "compose_opening", engine: "2d-animatic", templates: ["stage-curtain", "wanted-bounty", "comic-impact", "map-tour"], recipe: "compose_opening으로 극장 커튼 개막/수배서 컷 후 실제 맵 사건 현장으로 매치컷." },
        CUSTOM_2D_APPROACH,
      ],
      reason: "방탈출·감옥·주점 소동·코미디는 거창한 풍경 영상보다 실제 맵 현장에서 인물이 즉시 움직이고 부딪히는 라이브 무대(author_opening_stage)나 경쾌한 극장식 커튼/수배서 매치컷이 훨씬 생생합니다.",
    };
  }

  // 3. Default flagship choice for classic fantasy / medieval / village / JRPG — still presents 4 distinct paradigms!
  return {
    primary: "hd2d-diorama",
    specEngine: "hd2d-diorama",
    alternatives: ["2d-animatic", "voxel-baked-ao"],
    tool: "compose_3d_opening",
    suggestedArchetypes: ["diorama", "before-after", "tactical-map", "long-march"],
    suggestedTemplates: ["diorama", "before-after", "campfire-cosmos", "tactical-map", "party-lineup", "map-tour"],
    approaches: [
      { id: "3d-spatial", label: "HD-2D 일출 디오라마 Pro", tool: "compose_3d_opening", engine: "hd2d-diorama", recipe: "compose_3d_opening(engine:'hd2d-diorama')로 OPRN 건물·수면 반사·일출 조명·마을 주민 산책을 3D 공간으로 연출." },
      { id: "2d-thematic-motion", label: "2D 시네마틱 60기법 / 자유 레이어 작곡", tool: "compose_opening", engine: "2d-animatic", templates: ["diorama", "before-after", "campfire-cosmos", "party-lineup", "custom"], recipe: "전용 도트 CG와 compose_opening(60기법 또는 template:'custom')으로 사건 전후·모닥불 밤하늘·동료 실루엣을 역동적으로 구성." },
      EDITORIAL_APPROACH,
      STAGE_APPROACH,
    ],
    reason: "정통 JRPG·중세 판타지·마을/항구 모험은 HD-2D 디오라마(compose_3d_opening), 2D 시네마틱 모션/에디토리얼 OP(compose_opening), 또는 실제 시작 맵 라이브 무대(author_opening_stage) 중 이야기 시작 호흡에 맞는 방식을 골라 연출할 수 있습니다.",
  };
}

// ============================================================================
// Declarative 3D / 2.5D Opening Engine Specs (strictly typed & validated)
// ============================================================================

export type Vec3Tuple = [number, number, number];

export interface Opening3DShotCamera {
  readonly duration: number;
  readonly camFrom: Vec3Tuple;
  readonly camTo?: Vec3Tuple;
  readonly lookFrom: Vec3Tuple;
  readonly lookTo?: Vec3Tuple;
  readonly roll?: [number, number];
  readonly focusDist?: number;
  readonly subtitle?: string;
  readonly showTitle?: boolean;
}

export interface Hd2dBuildingPlacement {
  readonly assetId: string;
  readonly x: number;
  readonly z: number;
  readonly y?: number;
  readonly scale?: number;
}

export interface Hd2dActorSpec {
  readonly characterId: string;
  readonly from: [number, number];
  readonly to: [number, number];
  readonly y?: number;
  readonly dir?: "down" | "up" | "left" | "right";
  readonly scale?: number;
  readonly startTime?: number;
  readonly endTime?: number;
}

export interface Hd2dLampSpec {
  readonly x: number;
  readonly z: number;
  readonly y?: number;
  readonly color?: string;
  readonly intensity?: number;
}

export interface Hd2dDioramaSpec {
  readonly engine: "hd2d-diorama";
  readonly title: string;
  readonly subtitle?: string;
  readonly tag?: string;
  readonly mood?: "dawn" | "dusk" | "day" | "night";
  readonly world?: {
    readonly groundTile?: string;
    readonly terraces?: readonly { readonly x?: number; readonly z?: number; readonly w?: number; readonly d?: number; readonly h?: number; readonly stairs?: { readonly x?: number; readonly w?: number } }[];
    readonly water?: readonly { readonly x?: number; readonly z?: number; readonly w?: number; readonly d?: number; readonly bridgeAtZ?: number }[];
    readonly roads?: readonly { readonly x?: number; readonly z?: number; readonly y?: number; readonly w?: number; readonly d?: number }[];
  };
  readonly placements: readonly Hd2dBuildingPlacement[];
  readonly lamps?: readonly Hd2dLampSpec[];
  readonly actors?: readonly Hd2dActorSpec[];
  readonly shots: readonly Opening3DShotCamera[];
}

export interface DepthMesh25DShot {
  readonly duration: number;
  readonly resourceId: string;
  readonly depthResourceId?: string;
  readonly subtitle?: string;
  readonly chapter?: string;
  readonly chapterTitle?: string;
  readonly chapterCoords?: string;
  readonly rain?: boolean;
  readonly showTitle?: boolean;
  readonly camera?: {
    readonly from?: Vec3Tuple;
    readonly to?: Vec3Tuple;
    readonly lookFrom?: Vec3Tuple;
    readonly lookTo?: Vec3Tuple;
  };
}

export interface DepthMesh25DSpec {
  readonly engine: "depth-mesh-25d";
  readonly title: string;
  readonly subtitle?: string;
  readonly tag?: string;
  readonly displacementScale?: number;
  readonly shots: readonly DepthMesh25DShot[];
}

export type Ps1ModuleKind = "cyber-tower" | "neon-sign" | "monorail-viaduct" | "monolith-spire" | "hover-drone" | "orbital-planet";
export interface Ps1ModuleSpec {
  readonly kind: Ps1ModuleKind;
  readonly x?: number;
  readonly y?: number;
  readonly z?: number;
  readonly w?: number;
  readonly h?: number;
  readonly d?: number;
  readonly scale?: number;
  readonly rotY?: number;
  readonly variant?: "cyan" | "pink";
  readonly color?: string;
  readonly label?: string;
  readonly speed?: number;
  readonly radius?: number;
}

export interface Ps1Retro3DSpec {
  readonly engine: "ps1-retro-3d";
  readonly title: string;
  readonly subtitle?: string;
  readonly tag?: string;
  readonly fogColor?: string;
  readonly modules: readonly Ps1ModuleSpec[];
  readonly shots: readonly Opening3DShotCamera[];
}

export type Pixelated3DModuleKind =
  | "cliff-island"
  | "lighthouse"
  | "cottage"
  | "stone-ruins"
  | "pine-grove"
  | "wooden-pier"
  | "sailboat"
  | "sky-airship"
  | "sky-lanterns";

export interface Pixelated3DModuleSpec {
  readonly kind: Pixelated3DModuleKind;
  readonly x?: number;
  readonly y?: number;
  readonly z?: number;
  readonly scale?: number;
  readonly rotY?: number;
  readonly radius?: number;
  readonly height?: number;
  readonly roof?: "slate" | "terracotta";
  readonly count?: number;
  readonly from?: Vec3Tuple;
  readonly to?: Vec3Tuple;
}

export interface Pixelated3DSpec {
  readonly engine: "pixelated-3d";
  readonly title: string;
  readonly subtitle?: string;
  readonly tag?: string;
  readonly mood?: "twilight" | "day" | "golden-hour";
  readonly modules: readonly Pixelated3DModuleSpec[];
  readonly shots: readonly Opening3DShotCamera[];
}

export type VoxelModuleKind =
  | "sky-island"
  | "river-waterfall"
  | "citadel-keep"
  | "torii-shrine"
  | "timber-forge"
  | "windmill"
  | "cherry-blossom"
  | "autumn-maple"
  | "emerald-pine"
  | "lantern-post"
  | "voxel-airship";

export interface VoxelModuleSpec {
  readonly kind: VoxelModuleKind;
  readonly x?: number;
  readonly y?: number;
  readonly z?: number;
  readonly radius?: number;
  readonly rotY?: number;
}

export interface VoxelBakedAoSpec {
  readonly engine: "voxel-baked-ao";
  readonly title: string;
  readonly subtitle?: string;
  readonly tag?: string;
  readonly mood?: "golden-hour" | "dusk" | "day";
  readonly modules: readonly VoxelModuleSpec[];
  readonly shots: readonly Opening3DShotCamera[];
}

export type Opening3DEngineSpec =
  | Hd2dDioramaSpec
  | DepthMesh25DSpec
  | Ps1Retro3DSpec
  | Pixelated3DSpec
  | VoxelBakedAoSpec;

// ============================================================================
// Bundled Real OPRN Assets for HD-2D Diorama Pro (verified paths in public/assets/)
// ============================================================================

export const HD2D_BUILDING_IDS = new Set([
  "church-native",
  "brick-native",
  "cream-native",
  "ochre-native",
  "cabin-native",
]);

export const HD2D_TREE_IDS = new Set([
  "tree-oak",
  "tree-emerald",
  "tree-azure",
  "birch_tree",
]);

/** Maps curated HD-2D sprite IDs directly to bundled files under `public/assets/`. */
export const HD2D_BUNDLED_ASSET_MAP: Readonly<Record<string, string>> = {
  "church-native": "assets/beodeul-architecture/church-native.png",
  "brick-native": "assets/beodeul-architecture/brick-native.png",
  "cream-native": "assets/beodeul-architecture/cream-native.png",
  "ochre-native": "assets/beodeul-architecture/ochre-native.png",
  "cabin-native": "assets/beodeul-architecture/cabin-native.png",
  "tree-oak": "assets/beodeul-warm-trees/tree-3e8732.png",
  "tree-emerald": "assets/beodeul-warm-trees/tree-1a786c.png",
  "tree-azure": "assets/beodeul-warm-trees/tree-03a8f7.png",
  birch_tree: "assets/beodeul-objects/birch_tree.png",
  "flowers-blue": "assets/beodeul-ground/flowers-blue.png",
  "flowers-pink": "assets/beodeul-ground/flowers-pink.png",
  "flowers-white": "assets/beodeul-ground/flowers-white.png",
  flowerbed: "assets/beodeul-ground/flowerbed.png",
  barrel: "assets/beodeul-ground/barrel.png",
  firewood: "assets/beodeul-ground/firewood.png",
  anchor_decor: "assets/beodeul-objects/anchor_decor.png",
  barrel_cluster_3: "assets/beodeul-objects/barrel_cluster_3.png",
  barrel_fish_salted: "assets/beodeul-objects/barrel_fish_salted.png",
  barrel_planter_flowers: "assets/beodeul-objects/barrel_planter_flowers.png",
  bell_post_harbor: "assets/beodeul-objects/bell_post_harbor.png",
  boat_oars_leaning: "assets/beodeul-objects/boat_oars_leaning.png",
  boat_repair_trestle: "assets/beodeul-objects/boat_repair_trestle.png",
  bush_small_round: "assets/beodeul-objects/bush_small_round.png",
  campfire: "assets/beodeul-objects/campfire.png",
  candle_stand: "assets/beodeul-objects/candle_stand.png",
  canoe_upturned: "assets/beodeul-objects/canoe_upturned.png",
  cargo_net_bundle: "assets/beodeul-objects/cargo_net_bundle.png",
  cart_milk_small: "assets/beodeul-objects/cart_milk_small.png",
  cart_with_hay: "assets/beodeul-objects/cart_with_hay.png",
  cart_wooden_empty: "assets/beodeul-objects/cart_wooden_empty.png",
  well_wooden_roof: "assets/beodeul-objects/well_wooden_roof.png",
  "hamlet-meadow-0": "assets/beodeul-ground/hamlet-meadow-0.png",
  "hamlet-stone-0": "assets/beodeul-ground/hamlet-stone-0.png",
  "hamlet-steps-0": "assets/beodeul-ground/hamlet-steps-0.png",
};

export interface Hd2dCharacterPreset {
  readonly id: string;
  readonly sheet: 1 | 2 | 3;
  readonly index: number;
  readonly label: string;
}

export const HD2D_CHARACTER_PRESETS: readonly Hd2dCharacterPreset[] = [
  { id: "hero_boy", sheet: 1, index: 0, label: "모험가 소년" },
  { id: "hero_girl", sheet: 1, index: 1, label: "모험가 소녀" },
  { id: "knight", sheet: 1, index: 2, label: "기사" },
  { id: "mage", sheet: 1, index: 3, label: "마법사" },
  { id: "ranger", sheet: 1, index: 4, label: "레인저" },
  { id: "cleric", sheet: 1, index: 5, label: "성직자" },
  { id: "merchant", sheet: 2, index: 0, label: "상인" },
  { id: "elder", sheet: 2, index: 1, label: "마을 장로" },
  { id: "sailor", sheet: 2, index: 2, label: "항해사" },
  { id: "blacksmith", sheet: 2, index: 3, label: "대장장이" },
  { id: "guard", sheet: 3, index: 0, label: "경비병" },
  { id: "noble", sheet: 3, index: 1, label: "귀족" },
];

// ============================================================================
// Validation & Resource/Caption Extraction
// ============================================================================

export const PS1_MODULE_KINDS = ["cyber-tower", "neon-sign", "monorail-viaduct", "monolith-spire", "hover-drone", "orbital-planet"] as const;
export const PIXELATED_3D_MODULE_KINDS = ["cliff-island", "lighthouse", "cottage", "stone-ruins", "pine-grove", "wooden-pier", "sailboat", "sky-airship", "sky-lanterns"] as const;
export const VOXEL_MODULE_KINDS = ["sky-island", "river-waterfall", "citadel-keep", "torii-shrine", "timber-forge", "windmill", "cherry-blossom", "autumn-maple", "emerald-pine", "lantern-post", "voxel-airship"] as const;
export const ALL_3D_MODULE_KINDS = [...PS1_MODULE_KINDS, ...PIXELATED_3D_MODULE_KINDS, ...VOXEL_MODULE_KINDS] as const;

const PS1_KINDS = new Set<string>(PS1_MODULE_KINDS);
const PIXEL3D_KINDS = new Set<string>(PIXELATED_3D_MODULE_KINDS);
const VOXEL_KINDS = new Set<string>(VOXEL_MODULE_KINDS);

const HD2D_ASSET_ALIASES: Readonly<Record<string, string>> = {
  church: "church-native",
  cathedral: "church-native",
  chapel: "church-native",
  house: "brick-native",
  "brick-house": "brick-native",
  inn: "cream-native",
  shop: "ochre-native",
  cabin: "cabin-native",
  cottage: "cabin-native",
  tree: "tree-oak",
  oak: "tree-oak",
  "oak-tree": "tree-oak",
  pine: "tree-emerald",
  birch: "birch_tree",
  "birch-tree": "birch_tree",
  well: "well_wooden_roof",
  bell: "bell_post_harbor",
  anchor: "anchor_decor",
  cart: "cart_wooden_empty",
  flowers: "flowers-pink",
};

const MODULE_ALIASES_BY_ENGINE: Readonly<Record<"ps1-retro-3d" | "pixelated-3d" | "voxel-baked-ao", Readonly<Record<string, string>>>> = {
  "ps1-retro-3d": {
    tower: "cyber-tower",
    skyscraper: "cyber-tower",
    building: "cyber-tower",
    neon: "neon-sign",
    sign: "neon-sign",
    monorail: "monorail-viaduct",
    train: "monorail-viaduct",
    monolith: "monolith-spire",
    spire: "monolith-spire",
    drone: "hover-drone",
    planet: "orbital-planet",
  },
  "pixelated-3d": {
    island: "cliff-island",
    cliff: "cliff-island",
    house: "cottage",
    ruins: "stone-ruins",
    trees: "pine-grove",
    forest: "pine-grove",
    pier: "wooden-pier",
    dock: "wooden-pier",
    boat: "sailboat",
    ship: "sailboat",
    airship: "sky-airship",
    lanterns: "sky-lanterns",
  },
  "voxel-baked-ao": {
    "floating-island": "sky-island",
    island: "sky-island",
    waterfall: "river-waterfall",
    river: "river-waterfall",
    castle: "citadel-keep",
    keep: "citadel-keep",
    citadel: "citadel-keep",
    shrine: "torii-shrine",
    torii: "torii-shrine",
    forge: "timber-forge",
    smithy: "timber-forge",
    house: "timber-forge",
    sakura: "cherry-blossom",
    cherry: "cherry-blossom",
    maple: "autumn-maple",
    pine: "emerald-pine",
    tree: "emerald-pine",
    lantern: "lantern-post",
    lamp: "lantern-post",
    airship: "voxel-airship",
  },
};

/**
 * Normalizes common cross-tool parameter variations and natural-language assetId / module.kind synonyms
 * before strict validation so every LLM tier succeeds reliably on compose_3d_opening.
 */
export function normalizeOpening3DSpecInput(raw: unknown, fallbackTitle?: string): unknown {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return raw;
  const copy = structuredClone(raw) as Record<string, unknown>;

  // Title fallback from titleCard.title or project title when omitted
  const titleCard = copy.titleCard && typeof copy.titleCard === "object" && !Array.isArray(copy.titleCard)
    ? (copy.titleCard as Record<string, unknown>)
    : undefined;
  if ((typeof copy.title !== "string" || !copy.title.trim()) && typeof titleCard?.title === "string" && titleCard.title.trim()) {
    copy.title = titleCard.title.trim();
  }
  if ((typeof copy.title !== "string" || !copy.title.trim()) && typeof fallbackTitle === "string" && fallbackTitle.trim()) {
    copy.title = fallbackTitle.trim().slice(0, 120);
  }
  if (copy.subtitle === undefined && typeof titleCard?.subtitle === "string" && titleCard.subtitle.trim()) {
    copy.subtitle = titleCard.subtitle.trim().slice(0, 160);
  }

  if (copy.engine === "hd2d-diorama") {
    if (copy.placements === undefined) copy.placements = [];
    if (Array.isArray(copy.placements)) {
      copy.placements = copy.placements.map((item) => {
        if (!item || typeof item !== "object" || Array.isArray(item)) return item;
        const pl = item as Record<string, unknown>;
        if (typeof pl.assetId === "string") {
          const key = pl.assetId.trim().toLowerCase();
          const mapped = HD2D_ASSET_ALIASES[key];
          if (mapped) return { ...pl, assetId: mapped };
        }
        return pl;
      });
    }
  } else if (
    (copy.engine === "ps1-retro-3d" || copy.engine === "pixelated-3d" || copy.engine === "voxel-baked-ao")
    && Array.isArray(copy.modules)
  ) {
    const table = MODULE_ALIASES_BY_ENGINE[copy.engine];
    copy.modules = copy.modules.map((item) => {
      if (!item || typeof item !== "object" || Array.isArray(item)) return item;
      const m = item as Record<string, unknown>;
      if (typeof m.kind === "string") {
        const key = m.kind.trim().toLowerCase();
        const mapped = table[key];
        if (mapped) return { ...m, kind: mapped };
      }
      return m;
    });
  }

  // Normalize per-shot duration (ms -> sec), caption/captions/narration -> subtitle, and camera object <-> camFrom/lookFrom
  if (Array.isArray(copy.shots)) {
    const isDepthMesh = copy.engine === "depth-mesh-25d";
    copy.shots = copy.shots.map((item) => {
      if (!item || typeof item !== "object" || Array.isArray(item)) return item;
      const sh = { ...(item as Record<string, unknown>) };
      if (typeof sh.duration !== "number" && typeof sh.durationMs === "number" && Number.isFinite(sh.durationMs)) {
        sh.duration = Math.max(1, Math.min(30, Number((sh.durationMs / 1000).toFixed(2))));
      } else if (typeof sh.duration === "number" && Number.isFinite(sh.duration) && sh.duration >= 500) {
        sh.duration = Math.max(1, Math.min(30, Number((sh.duration / 1000).toFixed(2))));
      }
      if (sh.subtitle === undefined) {
        if (typeof sh.caption === "string" && sh.caption.trim()) {
          sh.subtitle = sh.caption.trim().slice(0, 200);
        } else if (Array.isArray(sh.captions)) {
          const joined = sh.captions.filter((c): c is string => typeof c === "string" && c.trim().length > 0).map((c) => c.trim()).join(" ");
          if (joined) sh.subtitle = joined.slice(0, 200);
        } else if (typeof sh.narration === "string" && sh.narration.trim()) {
          sh.subtitle = sh.narration.trim().slice(0, 200);
        }
      }
      const camObj = sh.camera && typeof sh.camera === "object" && !Array.isArray(sh.camera)
        ? (sh.camera as Record<string, unknown>)
        : undefined;
      if (!isDepthMesh) {
        if (sh.camFrom === undefined && Array.isArray(camObj?.from)) sh.camFrom = camObj.from;
        if (sh.camTo === undefined && Array.isArray(camObj?.to)) sh.camTo = camObj.to;
        if (sh.lookFrom === undefined && Array.isArray(camObj?.lookFrom)) sh.lookFrom = camObj.lookFrom;
        if (sh.lookTo === undefined && Array.isArray(camObj?.lookTo)) sh.lookTo = camObj.lookTo;
        if (Array.isArray(sh.camFrom) && sh.lookFrom === undefined) sh.lookFrom = [0, 2, 0];
      } else if (!camObj && (Array.isArray(sh.camFrom) || Array.isArray(sh.camTo))) {
        sh.camera = {
          ...(Array.isArray(sh.camFrom) ? { from: sh.camFrom } : {}),
          ...(Array.isArray(sh.camTo) ? { to: sh.camTo } : {}),
          ...(Array.isArray(sh.lookFrom) ? { lookFrom: sh.lookFrom } : {}),
          ...(Array.isArray(sh.lookTo) ? { lookTo: sh.lookTo } : {}),
        };
      }
      return sh;
    });
  }

  return copy;
}

function checkVec3(v: unknown, path: string): void {
  if (!Array.isArray(v) || v.length !== 3 || v.some((n) => typeof n !== "number" || !Number.isFinite(n))) {
    throw Error(`${path}: [x, y, z] finite number tuple required`);
  }
}

function checkShots3D(shots: unknown, path: string): void {
  if (!Array.isArray(shots) || shots.length < 1 || shots.length > 8) {
    throw Error(`${path}: 1..8 camera shots required`);
  }
  for (const [i, raw] of shots.entries()) {
    const p = `${path}[${i}]`;
    if (!raw || typeof raw !== "object" || Array.isArray(raw)) throw Error(`${p}: shot object required`);
    const s = raw as Record<string, unknown>;
    if (typeof s.duration !== "number" || !Number.isFinite(s.duration) || s.duration < 1 || s.duration > 30) {
      throw Error(`${p}.duration: finite number 1..30 seconds required`);
    }
    checkVec3(s.camFrom, `${p}.camFrom`);
    if (s.camTo !== undefined) checkVec3(s.camTo, `${p}.camTo`);
    checkVec3(s.lookFrom, `${p}.lookFrom`);
    if (s.lookTo !== undefined) checkVec3(s.lookTo, `${p}.lookTo`);
    if (s.subtitle !== undefined && (typeof s.subtitle !== "string" || s.subtitle.length > 200)) {
      throw Error(`${p}.subtitle: string <= 200 chars`);
    }
  }
}

function checkFiniteRange(v: unknown, path: string, min: number, max: number): void {
  if (typeof v !== "number" || !Number.isFinite(v) || v < min || v > max) {
    throw Error(`${path}: finite number ${min}..${max} required`);
  }
}

export function validateOpening3DSpec(value: unknown, path = "animatic.engine3d"): asserts value is Opening3DEngineSpec {
  if (!value || typeof value !== "object" || Array.isArray(value)) throw Error(`${path}: object required`);
  const s = value as Record<string, unknown>;
  if (typeof s.engine !== "string" || !(OPENING_3D_ENGINE_KINDS as readonly string[]).includes(s.engine)) {
    throw Error(`${path}.engine: expected one of ${OPENING_3D_ENGINE_KINDS.join(", ")}`);
  }
  if (typeof s.title !== "string" || !s.title.trim() || s.title.length > 120) {
    throw Error(`${path}.title: non-empty string <= 120 chars required`);
  }
  if (s.subtitle !== undefined && (typeof s.subtitle !== "string" || s.subtitle.length > 160)) {
    throw Error(`${path}.subtitle: string <= 160 chars`);
  }

  switch (s.engine) {
    case "hd2d-diorama": {
      if (!Array.isArray(s.placements) || s.placements.length > 120) {
        throw Error(`${path}.placements: array of <= 120 sprite placements required`);
      }
      for (const [i, item] of s.placements.entries()) {
        if (!item || typeof item !== "object") throw Error(`${path}.placements[${i}]: object required`);
        const pl = item as Record<string, unknown>;
        if (typeof pl.assetId !== "string" || !pl.assetId.trim()) throw Error(`${path}.placements[${i}].assetId: required`);
        checkFiniteRange(pl.x, `${path}.placements[${i}].x`, -200, 200);
        checkFiniteRange(pl.z, `${path}.placements[${i}].z`, -200, 200);
        if (pl.y !== undefined) checkFiniteRange(pl.y, `${path}.placements[${i}].y`, -50, 100);
        if (pl.scale !== undefined) checkFiniteRange(pl.scale, `${path}.placements[${i}].scale`, 0.1, 10);
      }
      if (s.actors !== undefined) {
        if (!Array.isArray(s.actors) || s.actors.length > 32) {
          throw Error(`${path}.actors: array of <= 32 actors required`);
        }
        for (const [i, item] of s.actors.entries()) {
          if (!item || typeof item !== "object" || Array.isArray(item)) {
            throw Error(`${path}.actors[${i}]: object required`);
          }
          const ac = item as Record<string, unknown>;
          if (typeof ac.characterId !== "string" || !ac.characterId.trim()) {
            throw Error(`${path}.actors[${i}].characterId: required`);
          }
        }
      }
      checkShots3D(s.shots, `${path}.shots`);
      return;
    }
    case "depth-mesh-25d": {
      if (!Array.isArray(s.shots) || s.shots.length < 1 || s.shots.length > 8) {
        throw Error(`${path}.shots: 1..8 depth-mesh shots required`);
      }
      for (const [i, item] of s.shots.entries()) {
        if (!item || typeof item !== "object" || Array.isArray(item)) throw Error(`${path}.shots[${i}]: object required`);
        const sh = item as Record<string, unknown>;
        if (typeof sh.duration !== "number" || !Number.isFinite(sh.duration) || sh.duration < 1 || sh.duration > 30) {
          throw Error(`${path}.shots[${i}].duration: 1..30s required`);
        }
        if (typeof sh.resourceId !== "string" || !sh.resourceId.trim()) throw Error(`${path}.shots[${i}].resourceId: required`);
        if (sh.depthResourceId !== undefined && (typeof sh.depthResourceId !== "string" || !sh.depthResourceId.trim())) {
          throw Error(`${path}.shots[${i}].depthResourceId: non-empty string`);
        }
        if (sh.subtitle !== undefined && (typeof sh.subtitle !== "string" || sh.subtitle.length > 200)) {
          throw Error(`${path}.shots[${i}].subtitle: string <= 200 chars`);
        }
        if (sh.chapter !== undefined && (typeof sh.chapter !== "string" || sh.chapter.length > 80)) {
          throw Error(`${path}.shots[${i}].chapter: string <= 80 chars`);
        }
        if (sh.chapterTitle !== undefined && (typeof sh.chapterTitle !== "string" || sh.chapterTitle.length > 120)) {
          throw Error(`${path}.shots[${i}].chapterTitle: string <= 120 chars`);
        }
        if (sh.chapterCoords !== undefined && (typeof sh.chapterCoords !== "string" || sh.chapterCoords.length > 80)) {
          throw Error(`${path}.shots[${i}].chapterCoords: string <= 80 chars`);
        }
      }
      return;
    }
    case "ps1-retro-3d":
    case "pixelated-3d":
    case "voxel-baked-ao": {
      const allowed = s.engine === "ps1-retro-3d" ? PS1_KINDS : s.engine === "pixelated-3d" ? PIXEL3D_KINDS : VOXEL_KINDS;
      if (!Array.isArray(s.modules) || s.modules.length < 1 || s.modules.length > 80) {
        throw Error(`${path}.modules: 1..80 modules required`);
      }
      for (const [i, item] of s.modules.entries()) {
        if (!item || typeof item !== "object" || Array.isArray(item)) throw Error(`${path}.modules[${i}]: object required`);
        const m = item as Record<string, unknown>;
        if (typeof m.kind !== "string" || !allowed.has(m.kind)) {
          throw Error(`${path}.modules[${i}].kind: invalid kind "${String(m.kind)}" for ${s.engine} (expected one of: ${[...allowed].join(", ")})`);
        }
        if (m.x !== undefined) checkFiniteRange(m.x, `${path}.modules[${i}].x`, -300, 300);
        if (m.y !== undefined) checkFiniteRange(m.y, `${path}.modules[${i}].y`, -200, 200);
        if (m.z !== undefined) checkFiniteRange(m.z, `${path}.modules[${i}].z`, -300, 300);
        if (s.engine === "voxel-baked-ao") {
          if (m.radius !== undefined) checkFiniteRange(m.radius, `${path}.modules[${i}].radius`, 4, 32);
        } else if (s.engine === "pixelated-3d") {
          if (m.radius !== undefined) checkFiniteRange(m.radius, `${path}.modules[${i}].radius`, 1, 40);
          if (m.height !== undefined) checkFiniteRange(m.height, `${path}.modules[${i}].height`, 1, 30);
          if (m.scale !== undefined) checkFiniteRange(m.scale, `${path}.modules[${i}].scale`, 0.1, 10);
          if (m.count !== undefined) checkFiniteRange(m.count, `${path}.modules[${i}].count`, 1, 120);
        } else {
          if (m.w !== undefined) checkFiniteRange(m.w, `${path}.modules[${i}].w`, 1, 80);
          if (m.h !== undefined) checkFiniteRange(m.h, `${path}.modules[${i}].h`, 1, 80);
          if (m.d !== undefined) checkFiniteRange(m.d, `${path}.modules[${i}].d`, 1, 80);
          if (m.radius !== undefined) checkFiniteRange(m.radius, `${path}.modules[${i}].radius`, 1, 80);
          if (m.scale !== undefined) checkFiniteRange(m.scale, `${path}.modules[${i}].scale`, 0.1, 10);
          if (m.speed !== undefined) checkFiniteRange(m.speed, `${path}.modules[${i}].speed`, -100, 100);
        }
      }
      checkShots3D(s.shots, `${path}.shots`);
      return;
    }
  }
}

/** Extracts project-owned resourceIds referenced by an engine3d spec (excludes built-in bundled sprite IDs). */
export function opening3DResourceIds(spec: Opening3DEngineSpec | undefined): string[] {
  if (!spec) return [];
  const ids: string[] = [];
  if (spec.engine === "depth-mesh-25d") {
    for (const sh of spec.shots) {
      ids.push(sh.resourceId);
      if (sh.depthResourceId) ids.push(sh.depthResourceId);
    }
  } else if (spec.engine === "hd2d-diorama") {
    for (const pl of spec.placements) {
      if (!(pl.assetId in HD2D_BUNDLED_ASSET_MAP)) ids.push(pl.assetId);
    }
  }
  return [...new Set(ids)];
}

/**
 * Extracts all bundled `public/assets/...` paths required by an engine3d spec at runtime
 * so web/desktop exports ship HD-2D buildings, ground tiles, and FantasyPeople charset sheets.
 */
export function opening3DBundledPublicPaths(spec: Opening3DEngineSpec | undefined): string[] {
  if (!spec) return [];
  const paths = new Set<string>();
  if (spec.engine === "depth-mesh-25d") {
    for (const sh of spec.shots) {
      for (const id of [sh.resourceId, sh.depthResourceId]) {
        if (typeof id === "string" && id.startsWith("assets/")) paths.add(id);
      }
    }
    return [...paths];
  }
  if (spec.engine !== "hd2d-diorama") return [];
  const groundKey = spec.world?.groundTile ?? "hamlet-meadow-0";
  if (HD2D_BUNDLED_ASSET_MAP[groundKey]) paths.add(HD2D_BUNDLED_ASSET_MAP[groundKey]!);
  if (HD2D_BUNDLED_ASSET_MAP["hamlet-stone-0"]) paths.add(HD2D_BUNDLED_ASSET_MAP["hamlet-stone-0"]!);
  for (const pl of spec.placements) {
    const mapped = HD2D_BUNDLED_ASSET_MAP[pl.assetId];
    if (mapped) paths.add(mapped);
  }
  const presetById = new Map(HD2D_CHARACTER_PRESETS.map((c) => [c.id, c]));
  const actors = Array.isArray(spec.actors) ? spec.actors : [];
  for (const ac of actors) {
    if (!ac || typeof ac !== "object") continue;
    const info = presetById.get(ac.characterId) ?? HD2D_CHARACTER_PRESETS[0]!;
    const sheet = Math.max(1, Math.min(3, Number(info.sheet) || 1));
    paths.add(`assets/generated/charsets/FantasyPeople${sheet}.png`);
  }
  return [...paths];
}

/** Extracts all caption/subtitle strings inside an engine3d spec for reading-time & review checks. */
export function opening3DCaptionText(spec: Opening3DEngineSpec | undefined): string[] {
  if (!spec) return [];
  const out: string[] = [];
  for (const sh of spec.shots) {
    if (typeof sh.subtitle === "string" && sh.subtitle.trim()) out.push(sh.subtitle.trim());
  }
  return out;
}

/** Computes total duration in milliseconds from a 3D spec's shots. */
export function opening3DTotalDurationMs(spec: Opening3DEngineSpec): number {
  const sec = spec.shots.reduce((sum, s) => sum + Math.max(1, Number(s.duration) || 5), 0);
  return Math.max(1000, Math.min(120_000, Math.round(sec * 1000)));
}
