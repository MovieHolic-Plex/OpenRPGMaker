// 조수 v2 할 일 목록(omo todo 를 본뜸 — senpi todotools 의 init/start/done/drop/append/view + 막힘).
// 순수 상태만 갖는다: 항목·상태 전이·막힘 연쇄·직렬화·사람이 읽는 체크리스트. 기계 확인(runTodoCheck)은 부르는 쪽(todoVerb·runtime)이 한다.
// 계약: 진행 중(in_progress)은 하나. 끝(completed)은 기계 확인이 통과해야 붙는다(부르는 쪽이 확인 결과를 넘긴다).
// 출처(source): model = 조수가 적은 항목, gate = 끝맺음 관문(기계 검사·게임 검사·출하 차단), critic = 독립 비평가·검토자, vqa = 화면 검수.
import { modelText, type CheckResult, type TodoCheck, type TodoItem, type TodoStatus } from "../todo/types";
import { refsLabel, type ProjectIndex } from "./refs";

type TodoSource = TodoItem["source"];

/** 항목마다 따로 드는 기록(모델에게는 안 보인다). 프로젝트에 같이 저장돼 다음 턴이 이어 받는다(restore — 그 턴 안에서만 뜻이 있는 칸은 뺀다). */
export interface TodoMeta {
  /** gate·critic·vqa 항목의 문제 열쇠 — 같은 문제가 다시 나오면 새 항목 대신 이 항목을 다시 연다. */
  key?: string;
  /** 마지막 실패(도구 거절·기계 확인 ✗)의 서명과 연속 횟수 — 같은 서명이 이어지면 막힘으로 닫는다. */
  failSig?: string;
  sigStreak?: number;
  lastFail?: string;
  /** 같은 실패의 영어 한 줄(모델용 재주입 글). */
  lastFailEn?: string;
  lastCheck?: CheckResult;
  /** 누가 닫았나 — model(조수의 done/drop/block) · auto(함수가 확인해 닫음). */
  closedBy?: "model" | "auto";
  /** block 을 한 번 되돌렸는가(거절 글이 이른 대안 동사를 안 써 봤을 때). */
  blockBounced?: boolean;
  /** 앞 실행에서 이어 받은 항목 — refs 가 없으면 이번 기준선 대비 «새로» 를 묻지 않는다. */
  restored?: boolean;
  /** H5 동사 범위로 하위 도구를 이미 한 번 돌려보냈나(항목마다 한 번). */
  scoped?: boolean;
  /** H8 전략 바꾸기 글을 이미 줬나(같은 거절 두 번 — 한 번은 막지 않고 전략을 준다, 그다음 같은 거절은 막는다). */
  strategyGiven?: boolean;
  /** H3 마지막 거절 뒤 고리가 고른 다음 호출(재주입 글이 쓴다). */
  nextCall?: { verb: string; text: string };
  /** 재주입 글에 실려 모델에게 일감으로 건네진 적이 있나(조수가 적은 항목은 묻지 않는다). */
  offered?: boolean;
  /** 이 항목을 하며 부른 쓰기 동사(최근 8개) — 다음 턴이 같은 길을 다시 걷지 않게. */
  tried?: string[];
  /** 막힌 때의 대상(맵·이벤트) 지문 — 다음 턴에 대상이 바뀌었는지 가른다(turn/carryOver.ts). */
  targetFp?: string;
}

/** 이어 받을 때 항목 하나를 어떻게 할지: 그대로(keep) · 다시 연다(reopen — 시도 수를 새로 센다) · 뺀다(drop, 이유). */
export type CarryDecision = "keep" | "reopen" | { readonly drop: string };
/** 그 턴 안에서만 뜻이 있어 이어 받지 않는 칸. */
const TURN_ONLY_META = ["blockBounced", "scoped", "strategyGiven", "nextCall", "restored"] as const;
const TRIED_MAX = 8;

/** 프로젝트에 같이 저장되는 모양(project.assistantTodo) — 다시 읽기·이어 하기에서 되살린다. */
export interface AssistantTodoState {
  readonly version: 1;
  readonly task: string;
  readonly at: number;
  readonly items: readonly TodoItem[];
  readonly meta: Readonly<Record<string, TodoMeta>>;
  /** 판정자들의 턴 사이 기억(화면 검수 장부 등) — 목록을 이어 받지 않는 턴에도 읽는다. */
  readonly memory?: Readonly<Record<string, unknown>>;
}

export interface TodoInput {
  readonly content: string;
  readonly id?: string;
  readonly check?: TodoCheck;
  readonly dependsOn?: readonly string[];
  readonly severity?: "polish";
  /** 모델이 받는 영어 글(관문 항목). */
  readonly en?: string;
}
export interface TodoPhaseInput { readonly phase: string; readonly items: readonly TodoInput[] }

/** 같은 항목이 몇 번 실패하면 막힘으로 닫나(대형 다중 맵 제작에서 일시 재시도로 전체 작업이 조기 중단되지 않게 6회 허용, 동일 실패 연속 2회는 즉시 차단). */
export const TODO_MAX_ATTEMPTS = 6;
/** 같은 실패 서명이 몇 번 이어지면 막힘으로 닫나. */
const TODO_SAME_FAIL_STREAK = 2;

export const isOpen = (status: TodoStatus): boolean => status === "pending" || status === "in_progress";
const MARK: Record<TodoStatus, string> = { pending: "○", in_progress: "→", completed: "✓", blocked: "✗막힘", dropped: "–뺌" };
const MARK_EN: Record<TodoStatus, string> = { pending: "○", in_progress: "→", completed: "✓", blocked: "✗blocked", dropped: "–dropped" };
const clip = (text: string, max: number) => (text.length > max ? `${text.slice(0, max)}…` : text);
/** 함수가 덧붙이는 묶음 이름의 영어(모델용 보기) — 조수가 지은 묶음 이름은 쓴 그대로 둔다. */
const PHASE_EN: Readonly<Record<string, string>> = { "함수 검사": "function checks", "비평": "critique", "요청 뼈대": "request skeleton" };
/** 관문 항목의 영어 글 상한 — 표의 글(가장 긴 것 450자) + 대상(이름·id·칸 여섯까지)이 잘리지 않을 만큼. 영어는 같은 뜻에 글자가 더 들지만 토큰은 덜 든다. */
const EN_MAX = 800;
const norm = (text: string) => text.toLowerCase().replace(/\s+/gu, " ").trim();

/** 확인 종류 한 줄. en 이면 모델용 영어(이름·대사 낱말은 그대로). */
export function checkLabel(check: TodoCheck | undefined, en = false): string {
  if (en) return checkLabelEn(check);
  if (!check || check.kind === "none") return "눈 확인";
  switch (check.kind) {
    case "place": return `장소 「${check.name}」${check.placeKind ? `(${check.placeKind})` : ""}`;
    case "person": return `인물 「${check.name}」${check.map ? ` @${check.map}` : ""}`;
    case "talk": return `「${check.who}」 대사${check.says ? ` «${check.says}»` : ""}`;
    case "battle": return `${check.boss ? "보스 " : ""}전투${check.who ? ` 「${check.who}」` : ""}${check.map ? ` @${check.map}` : ""}`;
    case "link": return `「${check.from}」→「${check.to}」 이동`;
    case "ending": return `엔딩 닿음${check.map ? ` @${check.map}` : ""}`;
    case "item": return `아이템 「${check.name}」${check.gives ? " 지급" : ""}`;
    case "present_evidence": return `증거 「${check.item}」 내밀기${check.to ? ` → ${check.to}` : ""}`;
    case "objective": return `목표 줄${check.text ? ` «${check.text}»` : ""}`;
    case "party_join": return `동료 「${check.name}」 합류${check.map ? ` @${check.map}` : ""}`;
    case "reachable": return `「${check.target}」까지 걸어 닿음${check.from ? ` (from ${check.from})` : ""}`;
    case "room_zones": return `「${check.map}」 구역 ${check.min ?? 2}개+(초점·갈 이유·반복)`;
    case "room_graph": return `「${check.map}」 방 그래프(방 수·연결·도달·계단·랜드마크)`;
    case "layout_built": return `「${check.map}」 칸 배치대로(방·기물·랜드마크)`;
    case "layout_review": return `「${check.map}」 자기 검토(review_layout)`;
    case "code_lock": return `번호 자물쇠 ${check.code}${check.on ? ` — 「${check.on}」` : ""}${check.hintAfter ? ` · ${check.hintAfter}번 틀리면 힌트` : ""}`;
    case "asked": return `바란 장치 ${check.what}(끝맺음 검사)`;
  }
}

function checkLabelEn(check: TodoCheck | undefined): string {
  if (!check || check.kind === "none") return "visual check";
  switch (check.kind) {
    case "place": return `place "${check.name}"${check.placeKind ? ` (${check.placeKind})` : ""}`;
    case "person": return `person "${check.name}"${check.map ? ` @${check.map}` : ""}`;
    case "talk": return `"${check.who}" talks${check.says ? ` «${check.says}»` : ""}`;
    case "battle": return `${check.boss ? "boss " : ""}battle${check.who ? ` "${check.who}"` : ""}${check.map ? ` @${check.map}` : ""}`;
    case "link": return `"${check.from}" → "${check.to}" transfer`;
    case "ending": return `ending reached${check.map ? ` @${check.map}` : ""}`;
    case "item": return `item "${check.name}"${check.gives ? " given" : ""}`;
    case "present_evidence": return `present evidence "${check.item}"${check.to ? ` → ${check.to}` : ""}`;
    case "objective": return `objective line${check.text ? ` «${check.text}»` : ""}`;
    case "party_join": return `companion "${check.name}" joins${check.map ? ` @${check.map}` : ""}`;
    case "reachable": return `"${check.target}" reachable on foot${check.from ? ` (from ${check.from})` : ""}`;
    case "room_zones": return `"${check.map}" has ${check.min ?? 2}+ zones (focal part, reason to visit, no repeated rows)`;
    case "room_graph": return `"${check.map}" built as the declared room graph (rooms, connections, reachability, stairs, landmarks)`;
    case "layout_built": return `"${check.map}" laid as the layout (regions and pieces on the map, landmark reachable)`;
    case "layout_review": return `"${check.map}" self-reviewed as a player (review_layout rounds)`;
    case "code_lock": return `number lock ${check.code}${check.on ? ` on «${check.on}»` : ""}${check.hintAfter ? `, hint after ${check.hintAfter} wrong tries` : ""}`;
    case "asked": return `asked feature ${check.what} (finish checks verify it)`;
  }
}

export class TodoStore {
  items: TodoItem[] = [];
  readonly meta = new Map<string, TodoMeta>();
  /** 조수가 init 을 한 번이라도 했나(또는 앞 실행 목록을 되살렸나). */
  initialized = false;
  /** 이번 쓰기 턴 시작 때 프로젝트 지문(맵·이벤트·아이템·적 그룹) — 판정의 changed 기준. */
  baseline: ProjectIndex | undefined;
  /** 판정자들의 턴 사이 기억 — 가게는 내용을 모른다(쓰는 쪽이 칸을 정한다). */
  memory: Record<string, unknown> = {};
  private seq = 0;

  private nextId(prefix = "t"): string {
    let id: string;
    do id = `${prefix}${++this.seq}`; while (this.items.some((i) => i.id === id));
    return id;
  }
  private metaOf(id: string): TodoMeta {
    let m = this.meta.get(id);
    if (!m) { m = {}; this.meta.set(id, m); }
    return m;
  }

  get(id: string): TodoItem | undefined { return this.items.find((i) => i.id === id); }
  /** 문제 열쇠(gate·critic·vqa)로 항목 찾기. */
  byKey(key: string): TodoItem | undefined { return this.items.find((i) => this.meta.get(i.id)?.key === key); }

  /** id 그대로 → 내용 그대로 → 내용 일부(하나만 맞을 때). */
  resolve(ref: string | undefined): TodoItem | undefined {
    const r = (ref ?? "").trim();
    if (!r) return undefined;
    const byId = this.items.find((i) => i.id === r);
    if (byId) return byId;
    const n = norm(r);
    const exact = this.items.filter((i) => norm(i.content) === n);
    if (exact.length === 1) return exact[0];
    const part = this.items.filter((i) => norm(i.content).includes(n) || n.includes(norm(i.content)));
    return part.length === 1 ? part[0] : undefined;
  }

  current(): TodoItem | undefined { return this.items.find((i) => i.status === "in_progress"); }
  open(): TodoItem[] { return this.items.filter((i) => isOpen(i.status)); }
  openCount(): number { return this.open().length; }

  /** 앞선 항목이 모두 끝났나(완료·뺌). 막힌 선행이 있으면 false. */
  private ready(item: TodoItem): boolean {
    return (item.dependsOn ?? []).every((dep) => { const d = this.get(dep); return !d || d.status === "completed" || d.status === "dropped"; });
  }

  /** 다음에 할 항목 — 진행 중이 있으면 그것, 없으면 순서상 첫 준비된 열린 항목. */
  next(): TodoItem | undefined {
    return this.current() ?? this.firstReady() ?? this.items.find((i) => i.status === "pending");
  }

  /**
   * 순서상 첫 준비된 열린 항목 — 기계 확인이 있는 항목을 먼저 고른다.
   * 2026-11-01 cheap r11 DeepSeek: 스스로 적은 확인 없는 「서재 확인」「물건을 보이게 배치」 항목이 맨 앞이라 10분 내내 가구만 찍고
   * 요청의 단서·자물쇠는 하나도 못 지었다. 확인 있는 항목(요청이 실제로 묻는 것)이 남아 있으면 그것부터 올린다.
   */
  private firstReady(): TodoItem | undefined {
    const ready = this.items.filter((i) => i.status === "pending" && this.ready(i));
    return ready.find((i) => i.check && i.check.kind !== "none") ?? ready[0];
  }

  /** 진행 중이 없으면 다음 항목을 진행 중으로 올린다(omo: 완료마다 첫 열린 항목이 자동으로 올라온다). */
  promote(): TodoItem | undefined {
    if (this.current()) return this.current();
    const n = this.firstReady();
    if (n) n.status = "in_progress";
    return n;
  }

  private add(phase: string, input: TodoInput, source: TodoSource, key?: string): TodoItem {
    const wanted = input.id?.trim().replace(/[^\p{L}\p{N}_-]/gu, "").slice(0, 24);
    const id = wanted && !this.items.some((i) => i.id === wanted) ? wanted : this.nextId(source === "model" ? "t" : source === "vqa" ? "v" : source === "critic" ? "c" : "g");
    const item: TodoItem = { id, phase: clip(phase.trim() || "할 일", 40), content: clip(input.content.trim(), 220), status: "pending", attempts: 0, source,
      ...(input.check ? { check: input.check } : {}),
      ...(input.dependsOn?.length ? { dependsOn: [...input.dependsOn] } : {}),
      ...(input.severity ? { severity: input.severity } : {}),
      ...(input.en?.trim() ? { en: clip(input.en.trim(), EN_MAX) } : {}) };
    this.items.push(item);
    if (key) this.metaOf(id).key = key;
    return item;
  }

  /** dependsOn 을 id 로 고친다(내용으로 적은 것도 받는다). 못 찾은 것은 버린다. */
  private linkDeps(items: readonly TodoItem[]): void {
    for (const item of items) {
      if (!item.dependsOn?.length) continue;
      const ids = item.dependsOn.map((d) => this.resolve(d)?.id).filter((d): d is string => !!d && d !== item.id);
      if (ids.length) item.dependsOn = [...new Set(ids)]; else delete item.dependsOn;
    }
  }

  /** 조수 목록을 새로 적는다 — 조수가 적은 항목만 바꾸고, 관문·비평·검수 항목은 남긴다. */
  init(phases: readonly TodoPhaseInput[]): TodoItem[] {
    // 앞 턴에서 막힌 채 이어 받은 조수 항목은 남긴다 — 새 목록이 덮으면 사용자에게 보고한 막힘이 말없이 사라진다.
    const carried = (i: TodoItem) => i.status === "blocked" && !!this.meta.get(i.id)?.restored;
    const kept = this.items.filter((i) => i.source !== "model" || carried(i));
    for (const i of this.items) if (i.source === "model" && !carried(i)) this.meta.delete(i.id);
    this.items = kept;
    const added = phases.flatMap((p) => p.items.filter((it) => it.content?.trim()).map((it) => this.add(p.phase, it, "model")));
    this.linkDeps(added);
    this.initialized = true;
    this.promote();
    return added;
  }

  /** 항목을 덧붙인다. key 가 같은 항목이 이미 있으면 새로 만들지 않고, 닫혀 있으면 다시 연다(시도 +1). 돌려주는 값: 새로 열린 항목. */
  append(phase: string, inputs: readonly (TodoInput & { key?: string })[], source: TodoSource): TodoItem[] {
    const opened: TodoItem[] = [];
    const fresh: TodoItem[] = [];
    for (const input of inputs) {
      if (!input.content?.trim()) continue;
      const same = input.key ? this.byKey(input.key) : undefined;
      if (same) {
        // 끝났다던 문제가 다시 나왔다 — 거짓 완료이거나 고치기가 효과가 없었다. 다시 열고 한 번 실패로 센다.
        // 막힘(이유를 적고 닫음)·뺌은 다시 열지 않는다 — 같은 문제가 남는 것이 당연하다(남은 문제로 보고된다).
        if (same.status === "completed") { same.attempts += 1; same.status = "pending"; delete this.metaOf(same.id).closedBy; opened.push(same); }
        // 같은 열쇠(맵마다 하나인 장소 고치기)라도 문제 글은 바뀐다 — 지금 글로 바꿔 둔다. 화면 검수 항목은 열쇠가 결함 하나라 글을 바꾸지 않는다.
        if (isOpen(same.status) && source !== "vqa") { same.content = clip(input.content.trim(), 220); if (input.en?.trim()) same.en = clip(input.en.trim(), EN_MAX); else delete same.en; }
        continue;
      }
      const item = this.add(phase, input, source, input.key);
      fresh.push(item); opened.push(item);
    }
    this.linkDeps(fresh);
    if (source === "model" && fresh.length) this.initialized = true;
    this.promote();
    return opened;
  }

  start(item: TodoItem, { resetBlocked = false }: { resetBlocked?: boolean } = {}): void {
    for (const i of this.items) if (i.status === "in_progress" && i !== item) i.status = "pending";
    const m = this.metaOf(item.id);
    if (item.status === "blocked") {
      delete item.blockedReason;
      if (resetBlocked) {
        // 막힌 항목을 모델이 todo(op:"start")로 명시 재시작하면 시도 수와 같은 실패 연속을 새로 센다(restore reopen 과 같은 규칙).
        item.attempts = 0;
        delete m.failSig;
        delete m.sigStreak;
        delete m.targetFp;
      }
    }
    item.status = "in_progress";
    delete m.closedBy;
  }

  /** 끝 표시. 확인 결과가 ✗ 면 끝나지 않는다(진행 중으로 남음, 실패 세기는 부르는 쪽이 recordFailure 로) — 돌려주는 값: 실제로 끝났나. */
  done(item: TodoItem, result: CheckResult | undefined, by: "model" | "auto" = "model"): boolean {
    const m = this.metaOf(item.id);
    if (result) m.lastCheck = result;
    if (result && !result.pass) {
      if (item.status !== "in_progress" && by === "model") this.start(item);
      return false;
    }
    item.status = "completed";
    delete item.blockedReason;
    m.closedBy = by;
    this.promote();
    return true;
  }

  /** 끝났던 항목이 지금 기계 확인에서 ✗ — 다시 연다(시도 +1). */
  reopen(item: TodoItem, result: CheckResult): void {
    item.attempts += 1;
    item.status = "pending";
    const m = this.metaOf(item.id);
    m.lastCheck = result;
    delete m.closedBy;
    this.promote();
  }

  drop(item: TodoItem, reason: string, by: "model" | "auto" = "model"): void {
    item.status = "dropped";
    item.blockedReason = clip(reason.trim() || "이유 없음", 200);
    this.metaOf(item.id).closedBy = by;
    this.promote();
  }

  /** 막힘으로 닫고, 이 항목에 기대는(dependsOn) 열린 항목도 막힘으로 닫는다. 돌려주는 값: 같이 닫힌 항목. */
  block(item: TodoItem, reason: string, by: "model" | "auto" = "model"): TodoItem[] {
    item.status = "blocked";
    item.blockedReason = clip(reason.trim() || "이유 없음", 240);
    this.metaOf(item.id).closedBy = by;
    const cascaded: TodoItem[] = [];
    let changed = true;
    while (changed) {
      changed = false;
      for (const other of this.items) {
        if (!isOpen(other.status) || !other.dependsOn?.length) continue;
        const dep = other.dependsOn.map((d) => this.get(d)).find((d) => d?.status === "blocked");
        if (!dep) continue;
        other.status = "blocked";
        other.blockedReason = `«${clip(dep.content, 40)}»(${dep.id}) 막힘에 기대 있음`;
        this.metaOf(other.id).closedBy = "auto";
        cascaded.push(other);
        changed = true;
      }
    }
    this.promote();
    return cascaded;
  }

  /**
   * 진행 중 항목의 실패 하나를 센다(쓰기 도구 거절·예외, 기계 확인 ✗). 같은 항목 3회째이거나 같은 실패 서명이 이어지면 막힘으로 닫는다.
   * 돌려주는 값: 막힘으로 닫았으면 그 이유.
   */
  recordFailure(item: TodoItem, sig: string, detail: string, detailEn?: string): string | undefined {
    const m = this.metaOf(item.id);
    item.attempts += 1;
    m.sigStreak = m.failSig === sig ? (m.sigStreak ?? 1) + 1 : 1;
    m.failSig = sig;
    m.lastFail = clip(detail, 300);
    m.lastFailEn = detailEn ? clip(detailEn, 300) : undefined;
    if (item.attempts >= TODO_MAX_ATTEMPTS) return `${item.attempts}번 실패 — 마지막: ${clip(detail, 160)}`;
    if ((m.sigStreak ?? 0) >= TODO_SAME_FAIL_STREAK) return `같은 실패가 ${m.sigStreak}번 이어짐 — ${clip(detail, 160)}`;
    return undefined;
  }

  /** 이 항목을 하며 부른 쓰기 동사를 적어 둔다. */
  noteTried(item: TodoItem, verb: string): void {
    const m = this.metaOf(item.id);
    m.tried = [...(m.tried ?? []).filter((v) => v !== verb), verb].slice(-TRIED_MAX);
  }

  /** 지금 열린 항목을 «모델에게 건넸다»로 표시한다 — 재주입 글을 만든 쪽이 부른다. */
  markOffered(): void { for (const i of this.open()) this.metaOf(i.id).offered = true; }

  /**
   * 막힌 항목이 완료를 막는가. 화면 검수 항목 가운데 다듬기 급과, 모델이 받아 보기 전에 코드가 닫은 것은 막지 않는다(보고에는 남는다).
   * 그 밖의 막힘(조수 항목·함수 검사·비평·모델이 받아 본 화면 검수 막음)은 막는다.
   */
  holds(item: TodoItem): boolean {
    if (item.status !== "blocked") return false;
    if (item.source !== "vqa") return true;
    const m = this.meta.get(item.id);
    return item.severity !== "polish" && !(m?.closedBy === "auto" && !m.offered);
  }

  counts(): { open: number; total: number; done: number; blocked: number; dropped: number } {
    const c = { open: 0, total: this.items.length, done: 0, blocked: 0, dropped: 0 };
    for (const i of this.items) {
      if (isOpen(i.status)) c.open += 1;
      else if (i.status === "completed") c.done += 1;
      else if (i.status === "blocked") c.blocked += 1;
      else c.dropped += 1;
    }
    return c;
  }

  /** 사람이 읽는 짧은 체크리스트(조수에게도 이 글을 준다). */
  view(maxItems = 40, en = false): string {
    if (en) return this.viewEn(maxItems);
    if (!this.items.length) return "할 일 목록이 비었다.";
    const c = this.counts();
    const lines = [`할 일 ${c.done}/${c.total} 끝 · 열림 ${c.open}${c.blocked ? ` · 막힘 ${c.blocked}` : ""}${c.dropped ? ` · 뺌 ${c.dropped}` : ""}`];
    let phase = "";
    for (const item of this.items.slice(0, maxItems)) {
      if (item.phase !== phase) { phase = item.phase; lines.push(`[${phase}]`); }
      const m = this.meta.get(item.id);
      const check = item.check && item.check.kind !== "none" ? ` · 확인: ${checkLabel(item.check)}${m?.lastCheck ? (m.lastCheck.pass ? " ✓" : ` ✗ ${clip(m.lastCheck.detail, 90)}`) : ""}` : "";
      const why = item.blockedReason ? ` — ${item.blockedReason}` : "";
      const bound = refsLabel(item.refs);
      const src = item.source === "model" ? "" : ` (${item.source === "gate" ? "함수 검사" : item.source === "critic" ? "비평" : "화면 검수"})`;
      lines.push(` ${MARK[item.status]} ${item.id} ${item.content}${src}${check}${bound ? ` · ${bound}` : ""}${item.attempts ? ` · 시도 ${item.attempts}` : ""}${why}`);
    }
    if (this.items.length > maxItems) lines.push(` …항목 ${this.items.length - maxItems}개 더`);
    return lines.join("\n");
  }

  /**
   * 모델이 받는 같은 체크리스트(영어). 항목 내용·막힘 이유는 쓴 글 그대로다(조수·사용자·검수가 쓴 글이라 옮기지 않는다) — 관문 항목만 영어 글(en)이 따로 있다.
   * 판정 글은 영어판(lastCheck.en)이 있으면 그것.
   */
  viewEn(maxItems = 40): string {
    if (!this.items.length) return "The todo list is empty.";
    const c = this.counts();
    const lines = [`Todo ${c.done}/${c.total} done · ${c.open} open${c.blocked ? ` · ${c.blocked} blocked` : ""}${c.dropped ? ` · ${c.dropped} dropped` : ""}`];
    let phase = "";
    for (const item of this.items.slice(0, maxItems)) {
      if (item.phase !== phase) { phase = item.phase; lines.push(`[${PHASE_EN[phase] ?? phase}]`); }
      lines.push(this.lineEn(item));
    }
    if (this.items.length > maxItems) lines.push(` …${this.items.length - maxItems} more items`);
    return lines.join("\n");
  }

  private lineEn(item: TodoItem): string {
    const m = this.meta.get(item.id);
    const check = item.check && item.check.kind !== "none" ? ` · check: ${checkLabel(item.check, true)}${m?.lastCheck ? (m.lastCheck.pass ? " ✓" : ` ✗ ${clip(m.lastCheck.en ?? m.lastCheck.detail, 90)}`) : ""}` : "";
    const why = item.blockedReason ? ` — ${item.blockedReason}` : "";
    const bound = refsLabel(item.refs, true);
    const src = item.source === "model" ? "" : ` (${item.source === "gate" ? "function check" : item.source === "critic" ? "critic" : "screen review"})`;
    return ` ${MARK_EN[item.status]} ${item.id} ${modelText(item)}${src}${check}${bound ? ` · ${bound}` : ""}${item.attempts ? ` · attempts ${item.attempts}` : ""}${why}`;
  }

  /**
   * 항목 하나를 고친 뒤 모델이 받는 짧은 목록(영어): 세는 줄 + 그 항목 + 아직 열린 항목(순서대로 maxOpen 개). 끝난·막힌·뺀 항목은 수로만 남는다.
   * 왜(2026-11-12 Haiku 게임 하나 r1v-fun 실측): todo 를 91번 불렀고 결과마다 목록 전체(평균 6.7천 자)가 돌아와, 대화에 쌓여 뒤 호출들이 다시 읽은 것이
   * 그 판 입력의 8.7% 였다(도구 결과 가운데 가장 큰 몫). 모델이 다음에 할 일을 고르는 데 필요한 것은 방금 고친 줄과 열린 줄이다 — 전체는 `todo view` 가 준다.
   * 목록이 짧으면(SHORT_LIST 이하) 전체가 더 싸고 분명하니 전체를 준다.
   */
  viewFocusEn(focusId: string | undefined, maxOpen = 8): string {
    if (this.items.length <= TodoStore.SHORT_LIST || !focusId) return this.viewEn(40);
    return this.briefEn(focusId, maxOpen);
  }
  /**
   * 열린 항목만(머리 줄 + 열린 줄 maxOpen 개) — 없는 id 로 부른 todo 의 거절 글에 싣는다. 전체 목록을 실으면 4,000자에서 잘려
   * 모델이 다른 id 를 다섯 번 넣어 보았다(r7a-harbour 003.1~003.5, N7).
   */
  viewOpenEn(maxOpen = 12): string {
    return this.items.length <= TodoStore.SHORT_LIST ? this.viewEn(40) : this.briefEn(undefined, maxOpen);
  }
  private briefEn(focusId: string | undefined, maxOpen: number): string {
    const c = this.counts();
    const lines = [`Todo ${c.done}/${c.total} done · ${c.open} open${c.blocked ? ` · ${c.blocked} blocked` : ""}${c.dropped ? ` · ${c.dropped} dropped` : ""}`];
    const focus = this.items.find((i) => i.id === focusId);
    if (focus) lines.push(this.lineEn(focus));
    const open = this.items.filter((i) => isOpen(i.status) && i.id !== focusId);
    for (const item of open.slice(0, maxOpen)) lines.push(this.lineEn(item));
    const hidden = this.items.length - (focus ? 1 : 0) - Math.min(open.length, maxOpen);
    if (hidden > 0) lines.push(` …${hidden} more not shown (${open.length > maxOpen ? `${open.length - maxOpen} open, ` : ""}the rest done, blocked or dropped) — todo view shows the whole list`);
    return lines.join("\n");
  }
  static readonly SHORT_LIST = 10;

  serialize(task: string): AssistantTodoState {
    return { version: 1, task: clip(task, 1500), at: Date.now(), items: this.items.map((i) => ({ ...i, ...(i.dependsOn ? { dependsOn: [...i.dependsOn] } : {}) })), meta: Object.fromEntries([...this.meta].map(([k, v]) => [k, { ...v }])),
      ...(Object.keys(this.memory).length ? { memory: { ...this.memory } } : {}) };
  }

  /** 앞 실행이 남긴 판정자 기억만 읽는다(목록은 건드리지 않는다). */
  loadMemory(state: unknown): void {
    const m = (state as Partial<AssistantTodoState> | undefined)?.memory;
    this.memory = m && typeof m === "object" ? { ...m } : {};
  }

  /**
   * 앞 실행이 남긴 목록을 되살린다. 열렸거나 막힌 항목이 없으면 아무것도 안 하고 false.
   * 막힌 항목은 막힌 채로, 시도 수·마지막 실패·부른 동사·막힌 이유와 함께 돌아온다 — 다시 열지는 decide 가 정한다(대상이 바뀌었거나 요청이 그 항목을 짚을 때).
   * 예전에는 막힌 항목을 모두 대기로 돌리고 기록을 지워, 이어 하는 턴마다 같은 항목을 처음부터 다시 다퉜다.
   */
  restore(state: unknown, decide: (item: TodoItem, meta: TodoMeta) => CarryDecision = () => "keep"): boolean {
    const s = state as Partial<AssistantTodoState> | undefined;
    if (!s || s.version !== 1 || !Array.isArray(s.items)) return false;
    const items = s.items.filter((i): i is TodoItem => !!i && typeof i === "object" && typeof (i as TodoItem).id === "string" && typeof (i as TodoItem).content === "string")
      .map((i) => ({ ...i, attempts: Number(i.attempts) || 0, status: (["pending", "in_progress", "completed", "blocked", "dropped"] as const).includes(i.status) ? i.status : "pending" }));
    if (!items.some((i) => isOpen(i.status) || i.status === "blocked")) return false;
    this.items = items;
    this.meta.clear();
    for (const i of items) {
      const old = (s.meta ?? {})[i.id];
      const meta: TodoMeta = old && typeof old === "object" ? { ...old } : {};
      for (const k of TURN_ONLY_META) delete meta[k];
      if (i.status === "in_progress") i.status = "pending";
      if (i.status === "blocked" || isOpen(i.status)) {
        const d = decide(i, meta);
        if (d === "reopen" && i.status === "blocked") {
          // 다시 여는 항목은 시도 수와 같은 실패 연속을 새로 센다. 마지막 실패 글과 부른 동사는 남아 재주입 글에 실린다.
          i.status = "pending"; delete i.blockedReason; i.attempts = 0;
          delete meta.closedBy; delete meta.failSig; delete meta.sigStreak; delete meta.targetFp;
        } else if (typeof d === "object") { i.status = "dropped"; i.blockedReason = clip(d.drop, 200); meta.closedBy = "auto"; }
      }
      this.meta.set(i.id, { ...meta, restored: true });
    }
    this.seq = items.length;
    this.initialized = true;
    this.promote();
    return true;
  }
}
