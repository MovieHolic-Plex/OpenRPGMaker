// 요청 의도 — 이 턴의 선언(declaration.ts — 모델이 todo init 의 turn 칸에 적는다)과 프로젝트 상태로 정한 기록. 범위·소리·전투·주제·도구 묶음을 여기서 정하고, 다른 파일은 이 기록(또는 readers.ts 의 읽는 함수)만 본다.
// 왜: 같은 결정(「게임 하나를 만드는 요청인가」)을 열세 파일이 따로 내려 서로 어긋났다 — 답을 내는 자리는 여기 하나다. 요청 낱말로 가르던 분류기는 지웠다(하네스 걷기 §10 1번):
// 선언이 없으면 고정 기본(scope edit)이다 — 낱말 판정으로 돌아가지 않는다(openwiki/assistant-v2.md 「요청 의도」).
import type { Project } from "@/project/types";
import type { AudioAsk } from "./audio";
import type { CombatAsk } from "./combat";
import { DEFAULT_TURN, declaredTurn, type RequestScope, type TurnDeclaration } from "./declaration";
import { isFreshProject } from "./scope";
import { isStartScreenRequest } from "@/ai/genrePresetBrief";
import { userText } from "./text";
import { declaredToolGroups, type ToolGroups } from "./toolGroups";
import { smallJobTools, type GameTopic, type JobFacets } from "./topics";

export type { RequestScope } from "./declaration";

/** 이 턴의 선언만 보고 정한 것. */
interface RequestText {
  /** 사용자가 쓴 글(의도 메모를 뗀 것). */ readonly own: string;
  /** 카드 고르기에 넘기는 글 — own 과 같다(옛 이름 가리기는 지웠다). */ readonly topic: string;
  /** 이 턴의 선언(선언이 없으면 DEFAULT_TURN). */ readonly turn: TurnDeclaration;
  /** 모델이 선언했다(false 면 고정 기본이다). */ readonly declared: boolean;
  readonly scope: RequestScope;
  /** 범위를 그렇게 정한 까닭(기록·보고용, 영어 한 줄). */ readonly why: string;
  /** 무엇을 바꾸라는 요청이다(질문이 아니다). */ readonly write: boolean;
  /** 앞 실행을 이어 하라는 요청이다. */ readonly continuation: boolean;
  /** 장소를 짓는다. */ readonly placeBuild: boolean;
  /** 맵 여러 장과 이야기를 한 번에 맡긴다(make_game). */ readonly makeGame: boolean;
  /** 방·맵 하나, 또는 방 하나짜리 게임이다. */ readonly oneRoom: boolean;
  readonly audio: AudioAsk;
  readonly combat: CombatAsk;
  readonly horror: boolean;
  /** 단서·자물쇠·탈출(퍼즐 사슬 동사를 싣는다). */ readonly puzzle: boolean;
  /** 엔딩·결말을 다룬다. */ readonly ending: boolean;
  readonly tools: ToolGroups;
  /** 선언한 주제 — 작은 요청에 게임 카드의 그 줄만 싣는다. */ readonly topics: readonly GameTopic[];
  /** 작은 일의 생김새 — 사람을 세우나, 사건을 짜나, 옮기기만 하나. */ readonly job: JobFacets;
  /** 작은 요청에 처음부터 실을 도구 이름(앞이 먼저). */ readonly smallTools: readonly string[];
}

/** 요청과 프로젝트를 같이 보고 정한 것. */
export interface RequestIntent extends RequestText {
  /** 이번 턴이 게임 하나를 짓는 일이다 — 범위가 wholeGame 이거나, 이어 하기가 게임 하나로 시작한 프로젝트를 잇는다. 출하 검사·끝맺음 조립·화면 검수가 이것으로 켜진다. */
  readonly wholeGame: boolean;
  /** 빈 프로젝트(이벤트·엔딩 없음)다. */ readonly fresh: boolean;
  /** 장소를 짓지 않는 요청이다(고치기·질문·소리·이어 하기) — 장소 카드·짓기 동사를 필요할 때만 싣는다. 빈 프로젝트에서 선언 전에는 false(§11 — 상태가 정한다). */ readonly editOnly: boolean;
}

const PUZZLE_TOPICS: ReadonlySet<GameTopic> = new Set<GameTopic>(["codeLock", "lockDoor", "gates", "hidePush"] as GameTopic[]);

/** 선언 → 소리 판정. scope audio 는 소리 일만이다. */
function audioOf(turn: TurnDeclaration): AudioAsk {
  const music = turn.audio === "music" || turn.audio === "both", sound = turn.audio === "sound" || turn.audio === "both";
  const only = turn.scope === "audio";
  return { music, sound, musicAsked: music, musicOnly: only && music && !sound, soundOnly: only && sound && !music, only };
}

/** 선언 → 전투 판정. */
function combatOf(turn: TurnDeclaration): CombatAsk {
  const encounters = !!turn.encounters, foes = !!turn.foes, boss = !!turn.boss;
  return { mentioned: encounters || foes || boss || !!turn.topics?.includes("battle"), randomEncounters: encounters, grinding: false, encounters, foes, boss };
}

/** 선언 → 주제(전투·오프닝 킷 선언이 부르는 주제를 더한다 — 옛 gameTopics 와 같은 짝). */
function topicsOf(turn: TurnDeclaration, combat: CombatAsk): readonly GameTopic[] {
  const hit = new Set<GameTopic>(turn.topics ?? []);
  if (combat.mentioned) hit.add("battle");
  if (combat.boss) hit.add("boss");
  if (combat.foes) hit.add("fieldEnemy");
  if (turn.kits?.includes("opening")) hit.add("opening");
  return [...hit];
}

function jobOf(turn: TurnDeclaration): JobFacets {
  const has = (j: string) => !!turn.jobs?.includes(j as never);
  const people = has("people"), logic = has("logic"), edits = has("move");
  return { people, logic, edits, sells: has("sell"), moveOnly: edits && !people && !logic };
}

const TEXT_MEMO = new Map<string, RequestText>();
const INTENT_MEMO = new Map<string, RequestIntent>();
const MEMO_MAX = 200;
function remember<T>(memo: Map<string, T>, key: string, make: () => T): T {
  const hit = memo.get(key);
  if (hit) return hit;
  if (memo.size >= MEMO_MAX) memo.delete(memo.keys().next().value!);
  const made = make();
  memo.set(key, made);
  return made;
}

/** 이 턴의 선언만으로 정하는 분류 — 같은 (글, 선언)은 한 번만 계산한다. 요청 낱말은 보지 않는다. */
export function readRequest(task: string | undefined): RequestText {
  const raw = String(task ?? "");
  const declared = declaredTurn(raw);
  const turn = declared ?? DEFAULT_TURN;
  return remember(TEXT_MEMO, `${raw}\u0000${JSON.stringify(turn)}`, () => {
    const scope = turn.scope;
    const audio = audioOf(turn), combat = combatOf(turn), topics = topicsOf(turn, combat), job = jobOf(turn);
    const tools = declaredToolGroups({ wholeGame: scope === "wholeGame", audio, combat, kits: turn.kits ?? [], topics, sells: job.sells });
    return {
      own: userText(raw), topic: userText(raw), turn, declared: !!declared, scope, why: declared ? "declared by the model" : "not declared — fixed default (edit)",
      write: scope !== "question", continuation: scope === "continue", placeBuild: scope === "place", makeGame: !!turn.manyMaps, oneRoom: !!turn.oneRoom,
      audio, combat, horror: !!turn.kits?.includes("horror"), puzzle: topics.some((t) => PUZZLE_TOPICS.has(t)), ending: topics.includes("ending"),
      tools, topics, job, smallTools: smallJobTools(topics, job, tools, audio, combat),
    };
  });
}

/**
 * 선언과 프로젝트 상태를 같이 본 분류 — (글, 선언, 프로젝트의 빈/청사진 상태)마다 한 번만 계산한다.
 * 이어 하기(scope continue)는 게임 하나로 시작한 프로젝트(청사진이 있다)에서 게임 하나 범위를 물려받는다.
 * 빈 프로젝트의 선언 전 차림은 첫 장소를 짓는 시작이다 — 장소 카드와 짓기 동사를 상태로 싣는다(§11 — 낱말로 고르지 않는다).
 */
export function classifyRequest(task: string | undefined, project: Pick<Project, "maps" | "endings" | "gameBlueprint"> & Partial<Pick<Project, "database">>): RequestIntent {
  const text = readRequest(task);
  const blueprint = project.gameBlueprint;
  const fresh = isFreshProject(project as Project);
  const key = [task ?? "", JSON.stringify(text.turn), fresh ? 1 : 0, blueprint ? 1 : 0].join("\u0000");
  return remember(INTENT_MEMO, key, () => {
    const inherits = text.scope === "continue" && !!blueprint;
    // 빈 프로젝트의 첫 화면 요청(앱이 붙인 봉투 «사용자 의도:»)은 선언 전에도 게임 하나의 첫 판이다 — 낱말이 아니라 앱 표지다.
    // 지시문·세계·변주 카드가 턴 시작에 정해지므로 여기서 정한다. 모델이 다른 범위를 선언하면 그 선언을 따른다.
    const startScreen = fresh && !text.declared && isStartScreenRequest(task);
    const wholeGame = text.scope === "wholeGame" || inherits || startScreen;
    const why = inherits ? `${text.why}; continues a whole-game blueprint` : startScreen ? "start-screen request on an empty project (app marker) — a first whole game until declared otherwise" : text.why;
    // 빈 프로젝트에서 선언 전(턴 시작의 지시문·처음 목록)은 첫 장소를 짓는 차림이다. 모델이 edit·question 등을 선언하면 그 선언을 따른다.
    const freshBuild = fresh && !text.declared;
    const editOnly = !!text.own.trim() && text.scope !== "wholeGame" && text.scope !== "place" && !freshBuild;
    // 지은 것을 고치는 작은 일·게임 하나를 잇는 «계속» 은 게임 도구 묶음을 받는다 — 이벤트를 찾고 고칠 도구가 있어야 한다.
    const editsBuilt = editOnly && !text.audio.only;
    const tools = !text.tools.game && (inherits || startScreen || editsBuilt)
      ? declaredToolGroups({ wholeGame: inherits || startScreen, editsBuilt, audio: text.audio, combat: text.combat, kits: text.turn.kits ?? [], topics: text.topics, sells: text.job.sells })
      : text.tools;
    return { ...text, why, wholeGame, fresh, tools, editOnly };
  });
}

/** 기록·보고에 남길 한 줄(영어). */
export function describeIntent(intent: RequestIntent): string {
  const marks = [intent.declared ? "" : "undeclared", intent.wholeGame && intent.scope !== "wholeGame" ? "whole game (inherited)" : "", intent.oneRoom ? "one room" : "", intent.audio.only ? "audio only" : "", intent.combat.encounters ? "encounters" : "", intent.tools.game ? "game tools" : ""].filter(Boolean);
  return `scope ${intent.scope} — ${intent.why}${marks.length ? ` [${marks.join(", ")}]` : ""}`;
}
