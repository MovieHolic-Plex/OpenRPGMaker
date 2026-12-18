// 조수 v2 — 짓기 명세(spec)와 빌더 계약.
//
// v2 의 한 줄: 모델은 «무엇을» 정하고(명세), 함수가 «어떻게» 짓고(결정론 빌더), 다른 눈이 1배 그림을 본다(비평가).
// 모델은 칸 번호·평면 문자열·좌표 목록을 쓰지 않는다. 빌더가 명세를 v1 의 결정론 도구 인자로 옮겨 부른다.
// 이 파일은 순수 타입이다 — 워커(scripts/lib/assistantV2Runtime.ts)와 테스트가 같이 읽는다.
import type { InteriorLayout } from "../place/interiorLayout";
import type { ToolContext, ToolResult } from "@/editor/tools/types";
import type { RoomDesign } from "@/editor/handInterior/designRoom";

export type PlaceType =
  | "interior" // 건물 안(방 하나 또는 여러 방) — 여관·선술집·천문대·가게·집 안
  | "village" // 바깥 마을(버들항 계열)
  | "dungeon" // 던전·탑·지하 묘지·신전(층 여럿 가능)
  | "cave" // 동굴(작은 던전)
  | "street" // 현대 일본 거리·골목(jp_city)
  | "house" // 현대 일본 집 실내(jp_city 실내) — 판타지 집 안은 interior
  | "world"; // 월드맵(바다·대륙·숲·산맥, 마을·던전 입구)

type PlaceSize = "small" | "medium" | "large";

/** 구역 하나 — 실내면 방, 마을·거리면 쓰임 있는 자리(광장·밭·공원…). */
export interface ZoneSpec {
  /** 구역 종류(낱말). 실내 방 종류(tavern·kitchen·study·library·bedroom…)나 바깥 자리(plaza·fields·well·park…). 카드의 낱말을 쓴다. */
  readonly kind: string;
  /** 이 구역이 무엇을 위한 곳인지 한 줄 — 비평가 보고와 고치기가 이 말로 구역을 찾는다. */
  readonly purpose?: string;
  /** 이 구역의 주인공 물건(낱말): 「망원경」「벽난로」「바 카운터」「계단」. 빌더가 부품 사전에서 찾아 놓는다. */
  readonly anchors?: readonly string[];
  /** (실내) 이 방에 놓을 기물 묶음 — 묶음 id 또는 몸통 기물 id(「bookshelf 2w」「forge」). 없으면 방 종류로 함수가 고른다. */
  readonly vignettes?: readonly string[];
  readonly size?: PlaceSize;
  /**
   * (손 도트 실내) 모델이 설계한 방 — 모양·바닥 크기·문 자리·재질과 가구 묶음(무엇을·몇 개·어느 벽/모서리/가운데·묶음 안 상대 칸·깔개).
   * 주면 빌더는 견본·묶음 고르기를 하지 않고 이 설계대로 지은 뒤 조화·검사만 한다(이름 맞춤·겹침 풀기·의자 방향·문 앞 통로·도달) — 고친 것을 결과에 돌려준다.
   */
  readonly design?: RoomDesign;
  /** 몇 층의 구역인가(실내·집, 기본 1). 2 이면 위층에 짓는다. */
  readonly floor?: number;
  /** 고치기에서 가리킬 이름(생략하면 kind). 방 그래프(PlaceSpec.connections)에서는 방 id. */
  readonly id?: string;
  /** (실내 방 그래프) 이 방의 대략 왼쪽 위 칸(x 오른쪽·y 아래, 원점은 아무 데나) — 함수가 이웃 방과 칸막이 1칸으로 붙인다(roomGraph.ts). */
  readonly x?: number;
  readonly y?: number;
  /** (실내 방 그래프) 이 방의 랜드마크 — design.groups 에 넣은 기물 id 하나(큰 여러 칸 기물 환영: great telescope·summoning circle·pulpit). */
  readonly landmark?: string;
  /** (실내 방 그래프) 이 방에 계단이 있다 — design.groups 에 계단 기물(stairs up wood·stairs down…)을 넣는다. 검사가 놓였는지·닿는지 본다. */
  readonly stairs?: "up" | "down" | "none";
  /** (실내 방 그래프) 방의 역할 낱말: main · side(곁방) · corridor · stairs. 검사·보고용. */
  readonly role?: string;
  /** (빌더 내부) 이미 지어진 방을 고칠 때 원래 크기·재질을 지킨다 — 모델 스키마에는 없다. */
  readonly keep?: { readonly w?: number; readonly h?: number; readonly floor?: string; readonly wall?: string };
}

/** 짓기 명세 — make_place 의 인자 하나. */
export interface PlaceSpec {
  readonly type: PlaceType;
  readonly name: string;
  /** make_place 가 처음 지을 때 넣는 무작위 값 — 같은 요청이 늘 같은 맵이 되지 않게 빌더가 씨앗·배치 변형에 섞는다. 고치기는 같은 값을 물려받는다. 모델은 쓰지 않는다. */
  readonly salt?: number;
  /** make_place 가 넣는 결정적 열쇠(프로젝트 열쇠 + 요청문) — 같은 게임·같은 요청이면 같은 방, 다른 게임이면 다른 설계를 고르게 실내 빌더가 견본·묶음 씨앗에 쓴다. 모델은 쓰지 않는다. */
  readonly variety?: string;
  /** 던전 바깥 문(make_place·make_game 이 넣는다, 모델은 쓰지 않는다): 들어오는 바깥 맵과 그 맵의 세계 방향 가장자리 길 칸 — author_dungeon entrance 로 바로 잇는다(dungeonGates.ts). */
  readonly gate?: { readonly fromMapId: string; readonly x: number; readonly y: number };
  /** 화풍 id(place/placeStyles.ts PLACE_STYLES — fantasy(기본) · joseon · kr-modern · jp-modern · wizarding · sengoku · modern · monster) 또는 world:<세계>:<종류> · pool:<칩셋>. 모델이 고른다 — 코드는 이름·요청 낱말로 고르지 않는다. */
  readonly style?: string;
  /** 그 화풍의 미리 짜인 판 id(조선 gungnae·inn, 마법 학교 great-hall·quidditch, 한국 거리 district·실내 program, 일본 region·program …). 모델이 고른다 — 없으면 그 화풍의 기본 판. */
  readonly preset?: string;
  /** 던전·동굴 주제: cave · catacomb · castle · temple · volcano · ice · mine … */
  readonly theme?: string;
  readonly size?: PlaceSize;
  readonly zones?: readonly ZoneSpec[];
  /** 장소 전체에 있어야 할 것(낱말): 마을 well·plaza·fields, 거리 vending·park, 던전 boss·chests·enemies … */
  readonly features?: readonly string[];
  /** 층 수(던전·탑·집). */
  readonly floors?: number;
  /** (실내 방 그래프) 방 쌍의 연결 — a·b 는 zones[].id, type door(문) · open(칸막이 없이 트임). 주면 방 배치를 함수가 고르지 않고 모델의 대략 자리를 조화만 한다. */
  readonly connections?: readonly { readonly a: string; readonly b: string; readonly type?: string }[];
  /** (실내 칸 배치, 2026-10-31) 모델이 쓴 칸 단위 배치(맵 크기·방 사각형·문 틈·입구·깔개·단·기물) — 주면 코드는 그대로 깔고 검증만 한다(interiorLayout.ts). */
  readonly layout?: InteriorLayout;
  /** (실내 방 그래프) 남쪽 출구가 나는 방(zones[].id) — 가장 남쪽이어야 한다. */
  readonly entrance?: string;
  /** (실내) 이 방이 든 집의 바깥 — 문이 달린 바깥 맵의 칩셋·집 킷·양식. 짓는 쪽(make_game·make_place)이 넣는다, 모델은 쓰지 않는다. 실내 빌더가 칩셋과 벽면을 여기서 고른다(builders/interiorExterior.ts). */
  readonly exterior?: { readonly tileset: string; readonly kit?: string; readonly style?: string; /** 모델이 스스로 큰 건물로 청한 장소(여관·회관·성당·성 같은 종류)의 문이다 — 겉의 크기 단을 모델의 배치에 요구해도 된다. 코드가 남은 문에서 골라 준 겉이면 없다. */ readonly asked?: boolean };
  /** 나가는 쪽. 실내는 기본 south. */
  readonly exits?: readonly ("south" | "north" | "east" | "west")[];
  /** (세계 장소) 목적표 — build_places 가 청사진에서 정해 넣는다(place/program.ts), 모델은 쓰지 않는다. 구성기가 이 역할 건물과 채움 집만 놓고 맵 크기도 여기서 나온다. */
  readonly program?: import("@/project/settlementProgram").SettlementProgram;
  /** 이미 있는 맵을 그 자리에서 다시 지을 때(고치기·「이 방을」). 생략하면 빌더가 정한다(빈 시작 맵이면 그 맵). */
  readonly mapId?: string;
  /** 어느 맵에 짓나(place/placeTarget.ts): current = 지금 보는 빈 맵을 크기에 맞춰 그 위에, new = 새 맵. 안 적으면 지금 맵이 빈 맵이면 current, 아니면 new. */
  readonly target?: "current" | "new";
  /** 맵 크기(칸). 크기를 스스로 정하는 빌더(마을·거리·지형)가 쓴다 — 실내·던전 등은 배치가 크기를 정하고 쓰지 않았다고 알린다. */
  readonly mapSize?: { readonly w: number; readonly h: number };
  /** 카드가 알려 준 빌더 손잡이(물·지붕·형태 등). 모르는 키는 빌더가 무시하고 경고한다. 씨앗(seed)은 모델이 쓰지 않는다 — make_place 가 버리고 요청·게임 열쇠로 정한다. */
  readonly hints?: Readonly<Record<string, string | number | boolean>>;
  /** (던전·동굴) 조수가 설계한 층 — 방(역할·크기·모양·자리·물·특징)·잇는 길·입구 쪽. 형식 src/editor/dungeonKit/designLayout.ts DungeonDesign. 함수는 조화·검사만. */
  readonly dungeonDesign?: import("@/editor/dungeonKit/designLayout").DungeonDesign;
  /** (여러 층 던전) 층마다 설계(아래층부터). */
  readonly floorDesigns?: readonly import("@/editor/dungeonKit/designLayout").DungeonDesign[];
  /** (던전, 칸 배치 bbox) 조수가 칸 단위로 쓴 층 배치 — 형식 src/editor/dungeonKit/bboxFloor.ts BBOX_DUNGEON_FORMAT. 함수는 검사하고 그대로 깐다. */
  readonly dungeonLayout?: import("@/editor/dungeonKit/bboxFloor").BboxDungeonLayout;
  /** (코드 지형 마을, 칸 배치 bbox) 조수가 칸 단위로 쓴 마을 배치 — 형식 src/editor/tools/bboxVillage.ts BBOX_VILLAGE_FORMAT. */
  readonly villageLayout?: import("@/editor/tools/bboxVillage").BboxVillageLayout;
  /** (평면 칩셋 마을, 얇은 캔버스 배치 — 2026-12-01 조선 탈빌더) 모델이 좌표·곡선 길·강·건물·소품을 직접 쓴 배치 — 형식 src/editor/tools/villageCanvas.ts VILLAGE_CANVAS_FORMAT. */
  readonly villageCanvas?: import("@/editor/tools/villageCanvas").VillageCanvasLayout;
}

/** 고치기 패치 — edit_place 의 인자. 명세의 그 부분만 바꾼 뒤 같은 빌더로 다시 짓는다. */
export interface PlacePatch {
  readonly mapId: string;
  readonly set?: Partial<Omit<PlaceSpec, "type" | "zones">>;
  readonly addZones?: readonly ZoneSpec[];
  /** (실내) 이 층의 구역 목록 전체 — 옛 방을 바꾼다(방 그래프 다시 짜기, set.connections 와 함께). */
  readonly zones?: readonly ZoneSpec[];
  /** 구역 id 또는 kind. */
  readonly removeZones?: readonly string[];
  /** 구역(id·kind)에 주인공 물건을 더한다. near = 비평가가 짚은 칸 근처(선택). */
  readonly addAnchors?: readonly { readonly zone?: string; readonly what: string; readonly near?: { readonly x: number; readonly y: number } }[];
  readonly addFeatures?: readonly string[];
  readonly removeFeatures?: readonly string[];
  /** 같은 명세의 다른 배치 후보·씨앗(「배치가 어색하다」). */
  readonly variant?: number;
  readonly seed?: number;
  /** 더 아늑하게·더 빽빽하게 같은 꾸밈 정도(0 보통 · 1 많이 · 2 가득). 빌더가 아는 만큼만. */
  readonly dressing?: number;
  /** (설계 방) 고친 방 설계 전체 — designZone(구역 id·kind, 생략하면 첫 설계 구역)의 design 을 바꿔 다시 짓는다. */
  readonly design?: RoomDesign;
  readonly designZone?: string;
  /** (칸 배치 장소) 지금 배치에 적용할 고침 — 기물 빼기/더하기·칸 통째 바꾸기(interiorLayout.applyLayoutPatch). */
  readonly layoutPatch?: import("../place/interiorLayout").LayoutPatch;
  /** (칸 배치 장소) 자기 비평 한 바퀴를 «고칠 것 없음»으로 마칠 때 — 무엇을 보고 왜 괜찮은지. 다시 깔지 않는다. */
  readonly layoutReview?: string;
}

/** 빌더가 실제로 부른 v1 결정론 도구 하나. */
export interface BuilderCall {
  readonly tool: string;
  readonly args: Record<string, unknown>;
  readonly ok: boolean;
  readonly summary: string;
}

export interface PlaceBuildResult {
  readonly ok: boolean;
  /** 이번 짓기로 만들거나 바꾼 맵 전부(층 포함). 첫째가 대표 맵. */
  readonly mapIds: readonly string[];
  /** 들어오는 칸(시작·입구). 기계 검사의 도달 출발점. */
  readonly entrance?: { readonly mapId: string; readonly x: number; readonly y: number };
  readonly summary: string;
  readonly warnings: readonly string[];
  /** 요청했지만 그림·부품이 없어 못 놓은 것 — 보고에 그대로 쓴다(지어낸 대체물 금지). */
  readonly missingArt: readonly string[];
  readonly calls: readonly BuilderCall[];
  /** 빌더 전용 상태(다음 고치기에서 같은 빌더가 받는다): 예) 실내 마지막 도구 인자. */
  readonly state?: unknown;
  /** 다시 짓기에서 옛 맵을 덮어 지을 수 없어 새 id(mapIds[0])로 짓고 옛 맵을 지웠을 때의 옛 id — 부르는 쪽이 체크포인트 뒤 옛 id 로 되돌린다(place/keepMapId.ts). */
  readonly relaidFrom?: string;
}

/** 이 실행에서 지은 장소 하나의 기록 — 고치기는 이것을 고친다. */
export interface PlaceRecord {
  readonly builder: string;
  readonly spec: PlaceSpec;
  readonly result: PlaceBuildResult;
  readonly rounds: number;
  /** 더 나빠져 되돌린 고치기 수 — 첫 되돌림은 고치기 횟수에 세지 않는다(G28). */
  readonly reverts?: number;
}

/** 빌더가 v1 도구를 부르는 창구. 실행기가 시공 재생 기록·도구 기록을 붙여 준다. */
export interface BuildRun {
  readonly ctx: ToolContext;
  /** v1 레지스트리 도구를 이 실행의 사본(ctx.project) 위에서 부른다. 실패해도 던지지 않는다 — ok 를 본다. */
  call(tool: string, args: Record<string, unknown>): ToolResult;
  /** 부른 기록(보고·디버그). */
  readonly calls: BuilderCall[];
}

export interface PlaceBuilder {
  readonly id: string;
  /** 이 빌더가 맡는 명세인가. */
  accepts(spec: PlaceSpec): boolean;
  /** 명세 → v1 도구 호출. previous 가 있으면 같은 맵을 그 자리에서 다시 짓는다. */
  build(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): PlaceBuildResult;
  /** 구성기가 한 번에 짜는 장소 — 같은 맵을 다시 짓지 않는다(edit_place 는 짓기 전에 거절하고 그 맵에서 되는 도구를 이른다, place/onePass.ts). */
  readonly onePass?: true;
  /** (선택) 짓기 전에 기다릴 지연 재료 — 도구의 async prepare(예: build_monster_game 의 캠페인 모듈). */
  prepare?(spec: PlaceSpec): Promise<void>;
}

/** 사람(NPC) 명세 — add_people 의 인자 하나. */
export interface PersonSpec {
  readonly role: string; // 문지기·촌장·상인…
  readonly name?: string;
  /** 어디에: 「입구」「광장」「카운터 뒤」 같은 자리 낱말, 또는 칸. */
  readonly where?: string;
  readonly at?: { readonly x: number; readonly y: number };
  readonly mapId?: string;
  /** 외형 낱말(경비병·노인·소녀…). chip 을 주지 않을 때 빌더가 캐릭터 목록에서 고른다. */
  readonly looks?: string;
  /** [Available NPC chips] 목록에서 직접 고른 칩 id(예: "actor2#6", "fp1#2", "people2#7" 또는 업로드 textureKey#index). */
  readonly chip?: string;
  /** 대사: 처음 말 걸 때 / 두 번째부터(선택). 줄 여럿이면 배열. */
  readonly firstTalk?: readonly string[];
  readonly laterTalk?: readonly string[];
  readonly movement?: "still" | "wander" | "patrol";
  /** 이 사람이 파는 물건 — 말을 걸면(대사 뒤에) 상점이 열린다. item 은 아이템·장비의 이름이나 id. 없는 이름은 값만 있는 잡화로 새로 만든다. */
  readonly sells?: readonly { readonly item: string; readonly price?: number }[];
}

/** 사건·컷신 명세 — add_event 의 인자. */
export interface EventSpec {
  readonly kind: "cutscene" | "talk" | "trigger";
  readonly mapId?: string;
  /** 언제: 게임 시작 자동 재생 / 맵 진입 / 특정 구역 접근(보편적 컷신 기본) / 단일 1칸 밟기 / 말을 걸면. */
  readonly when?: "game-start" | "enter" | "area" | "touch" | "talk";
  readonly where?: string;
  readonly at?: { readonly x: number; readonly y: number };
  /** when:'area' 일 때 대상 기존 명명 로케이션 ID 또는 이름. 생략 시 where 로 매칭하거나 자동 구역 생성. */
  readonly location?: string;
  /** when:'area' 일 때 직접 지정하는 트리거 구역 사각형({x,y,w,h,name?}). */
  readonly area?: { readonly x: number; readonly y: number; readonly w: number; readonly h: number; readonly name?: string };
  /** when:'area' 로 자동 구역을 만들 때 중심 기준 반경(1~4칸, 기본 1 = 3×3 이상 또는 길목 폭). */
  readonly radius?: number;
  /** 이 NPC(이름)와 대화가 끝나면 이어서 재생 — 그 NPC 의 말 걸기 끝에 붙는다(한 번만). */
  readonly after?: string;
  /** after 장면 뒤 그 NPC 가 하는 말(없으면 원래 대사). */
  readonly afterTalk?: readonly string[];
  /** after NPC 의 어느 말 걸기 페이지에 이을지(0부터). 말 걸기 페이지가 여럿이면 꼭 고른다. */
  readonly afterPage?: number;
  /** 이 맵에 이미 있는 장면 이벤트 id — 그 자리·그 이벤트의 컷신 페이지를 새 비트로 다시 쓴다(새 이벤트를 하나 더 만들지 않는다). 장면 손질 검사가 짚은 장면을 고칠 때. */
  readonly redo?: string;
  /** 함수끼리만(모델 스키마 밖): 맵마다 하나인 자동 장면 자리 id 를 따로 준다 — 엔딩 장면이 오프닝 자리를 덮지 않게. */
  readonly hostId?: string;
  /** 비트 목록 — 사람 낱말(주인공·촌장)·움직임·대사. 빌더가 컷신 도구의 장면 명령으로 옮긴다. */
  readonly beats: readonly EventBeat[];
}
export type EventBeat =
  | { readonly do: "walk"; readonly who: string; readonly to: string | { readonly x: number; readonly y: number } }
  | { readonly do: "say"; readonly who: string; readonly text: string }
  | { readonly do: "appear"; readonly who: string; readonly where: string | { readonly x: number; readonly y: number }; readonly looks?: string }
  | { readonly do: "face"; readonly who: string; readonly toward: string }
  | { readonly do: "wait"; readonly ms: number }
  | { readonly do: "fade"; readonly dir: "in" | "out" }
  /** 화면 색 — 밤·저녁·새벽·회상(세피아)·clear(원래대로). 컷신 뒤에도 남는다(밤이 되면 밤으로 남음). */
  | { readonly do: "tint"; readonly tone: "night" | "dusk" | "dawn" | "sepia" | "clear" }
  /** 카메라 — to=자리 낱말·사람 이름·'x,y' 로 옮겨 보여 주고, 'back' 이면 주인공에게 돌아온다(안 돌려도 끝에 돌아온다). */
  | { readonly do: "camera"; readonly to: string | { readonly x: number; readonly y: number } }
  /** 인물 모습 — shadow=검은 실루엣, ghost=반투명으로 뜸, normal=되돌림. */
  | { readonly do: "look"; readonly who: string; readonly as: "shadow" | "ghost" | "normal" }
  /** 인물이 연기처럼 사라진다(그 뒤 맵에서 안 보임). */
  | { readonly do: "vanish"; readonly who: string }
  /** 실제 날씨(setWeather) — 비·폭풍·눈·안개, none 이면 갬. 컷신 뒤에도 남는다. tint 는 화면 색일 뿐 날씨가 아니다. */
  | { readonly do: "weather"; readonly weather: "rain" | "storm" | "snow" | "fog" | "meteor" | "petals" | "none"; readonly intensity?: number }
  /** 화면 흔들림(지진·쿵) — 카메라 이동으로 흉내 내지 않는다. */
  | { readonly do: "shake"; readonly strength?: "weak" | "medium" | "strong"; readonly axis?: "both" | "horizontal" | "vertical"; readonly ms?: number }
  /** 번쩍(번개·폭발·마법) — 페이드 아웃으로 흉내 내지 않는다. */
  | { readonly do: "flash"; readonly color?: string; readonly ms?: number }
  /** 배경 음악 바꾸기·효과음·멈춤 — query 는 음원 찾을 낱말(festival·battle·town·sad…). */
  /** 머리 위 감정 표시(!·?·♥·땀·…) — 대사창으로 흉내 내지 않는다. */
  | { readonly do: "emote"; readonly who: string; readonly emote: string }
  | { readonly do: "music"; readonly action?: "bgm" | "se" | "bgs" | "stop" | "fade"; readonly query?: string }
  /** 플레이어가 고르는 말 — 갈래마다 대답 대사와 결과(돈·물건). 흥정·설득·고백처럼 고른 말에 따라 반응이 달라야 할 때. */
  | { readonly do: "choose"; readonly who?: string; readonly text?: string; readonly options: readonly ChooseOption[] }
  /** 두 인물 이상 근접 다툼·결투·동시 난투 연출(pace·mood·style로 가벼운 투닥거림부터 느리고 진지한 검극·일섬·다인 난투까지). */
  | {
    readonly do: "clash";
    readonly a?: string;
    readonly b?: string;
    /** 3명 이상 동시 난투극 참가 인물 목록(주면 모두 가까이 모여 동시에 격돌). */
    readonly fighters?: readonly string[];
    readonly rounds?: number;
    readonly style?: "duel" | "brawl" | "shove" | "cross";
    readonly pace?: "slow" | "normal" | "fast";
    readonly mood?: "comic" | "serious" | "heavy" | "desperate";
    readonly finisher?: "none" | "knockback" | "kneelA" | "kneelB" | "fallA" | "fallB";
  }
  /** 파티클 효과(sparkle·magic·heal·fire·smoke·dust·explosion·splash·paper·petals). */
  | { readonly do: "particles"; readonly who?: string; readonly preset: string; readonly ms?: number };
interface ChooseOption {
  readonly label: string;
  /** 고른 뒤 대사 — 「이름: 대사」 또는 그냥 대사(choose 의 who 가 말한다). */
  readonly lines?: readonly string[];
  /** 돈 — 음수는 낸다(-25), 양수는 받는다. 낼 돈이 모자라면 그 갈래는 «돈이 모자란다» 대사로 끝난다. */
  readonly gold?: number;
  /** 받는 물건 이름(DB 아이템 이름) · 개수. */
  readonly item?: string;
  readonly count?: number;
}

/** 없는 기물 — draw_object 의 인자. */
export interface ObjectSpec {
  readonly what: string; // 「놋쇠 태엽 지구본」
  readonly description?: string;
  readonly mapId?: string;
  /** 놓을 자리 낱말 또는 칸. */
  readonly where?: string;
  readonly at?: { readonly x: number; readonly y: number };
  /** 칩셋에 이름이 정확히 같은 기물이 있다고 거부됐지만 봤더니 다른 물건일 때 — 그 id 들(거부 메시지에 나온 id). */
  readonly notThese?: readonly string[];
}

/** 사람·사건 빌더 결과(장소와 같은 모양으로 보고·검사에 쓴다). */
export interface ContentBuildResult {
  readonly ok: boolean;
  readonly mapIds: readonly string[];
  readonly summary: string;
  readonly warnings: readonly string[];
  readonly missingArt: readonly string[];
  readonly calls: readonly BuilderCall[];
  /** 만든 이벤트 id(맵별). */
  readonly eventIds?: readonly { readonly mapId: string; readonly eventId: string }[];
  /** eventIds 와 같은 순서 — 그 이벤트가 다음 고리에 넘기는 것(켜는 스위치·주는 물건). 사슬 빌더만 채운다(모델에게 가는 결과에는 싣지 않는다). */
  readonly gives?: readonly ({ readonly switchId?: string; readonly itemId?: string } | undefined)[];
  /** 편집기에 띄울 카드 요청(그리기 카드 등) — 동사 결과 data 로 실려 편집기가 카드를 연다. */
  readonly card?: unknown;
}

export type Side = "north" | "south" | "east" | "west";
