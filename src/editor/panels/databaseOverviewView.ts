// 데이터베이스 '개요' — 「플레이어의 첫 10초」 브리프 보드 + 접이식 밸런스·수치 서랍.
//
// 숫자 KPI 나열 대신 창작자가 한눈에 게임을 읽을 수 있게 배치한다:
//   1. 게임 정체성 헤더: 프로젝트 제목 · 세계 개요(worldCanon) · 설정집 문서 칩 · 핵심 규칙(전투방식·해상도)
//   2. 플레이어의 첫 10초: 0초 타이틀 화면 → 3초 오프닝 → 6초 첫 맵(실제 타일 썸네일+시작 핀+자동 이벤트) + 첫 대사 인용
//   3. 10초 시작 파티(초상화) + 주요 주민 & 끝 장면(엔딩·게임오버)
//   4. 하단 접이식 「밸런스 그래프 · 컬렉션 현황」(<details>, 기본 접힘)
//      - 9개 컬렉션 바로가기 칩 (db-overview-stat-*)
//      - 파티 전투력 곡선 (partyPowerCurve → SVG)
//      - 몬스터 HP vs 한 방 피해 (enemyScatter → SVG)
//      - 문제 감지 카드 (detectBalanceIssues → 해당 탭 점프, G006)
//
// 성능 계약: 무거운 밸런스 계산(곡선/산점도/감지)은 requestIdleCallback(폴백 200ms)으로 지연 주입.
// 읽기 전용: store 쓰기 경로가 전혀 없다.
import type { DatabaseCollection } from "@/editor/databaseActions";
import { databaseTabLabel, switchDatabaseActiveTab, type DatabaseTab } from "@/editor/panels/database";
import {
  detectBalanceIssues,
  enemyScatter,
  partyPowerCurve,
  type BalanceIssue,
  type BalanceIssueKind,
  type EnemyScatterPoint,
  type PartyPowerCurvePoint,
} from "@/editor/panels/databaseBalanceCompute";
import { renderCastAndEndingRow, renderFirst10Storyboard, type OverviewNavActions } from "@/editor/panels/databaseOverviewFirst10";
import { requestSystemSection } from "@/editor/panels/databaseSystemView";
import { WORLD_CANON_TONE_LABELS } from "@/editor/panels/databaseWorldCanonFields";
import { BATTLE_METHOD_LABELS, battleMethodOf } from "@/project/battleMethod";
import { resolvePlayResolution } from "@/project/playResolution";
import { store } from "@/project/store";
import { resolveWorldCanon, worldCanonHasContent } from "@/project/world/canon";
import { clearChildren, el } from "@/util/dom";

// DatabaseRecords 의 9개 컬렉션 — DatabaseCollection(= keyof DatabaseRecords)과 동일한 집합.
const STAT_COLLECTIONS: readonly { readonly collection: DatabaseCollection; readonly label: string }[] = [
  { collection: "actors", label: "주인공" },
  { collection: "classes", label: "직업" },
  { collection: "skills", label: "스킬" },
  // 라벨은 도착 탭의 레일 라벨과 같은 말을 쓴다(database.ts 의 tabs 표가 정본).
  { collection: "items", label: "아이템·장비" },
  { collection: "equipment", label: "장비" },
  { collection: "enemies", label: "전투 몬스터" },
  { collection: "troops", label: "적 그룹" },
  { collection: "states", label: "상태" },
  { collection: "battleAnimations", label: "전투 애니메이션" },
];

const IDLE_FALLBACK_MS = 200;
const PARTY_CURVE_MAX_LEVEL = 50;

const ISSUE_JUMP_TAB: Partial<Record<BalanceIssueKind, DatabaseTab>> = {
  overheal: "items",
  "boss-hp-spike": "enemies",
  "skill-stagnation": "classes",
};

const STAT_TAB: Record<DatabaseCollection, DatabaseTab> = {
  actors: "actors",
  classes: "classes",
  skills: "skills",
  items: "items",
  equipment: "equipment",
  enemies: "enemies",
  troops: "troops",
  states: "states",
  battleAnimations: "animations",
};

const SVG_NS = "http://www.w3.org/2000/svg";

export function renderOverviewTab(host: HTMLElement, _rerender: () => void): void {
  clearChildren(host);
  const project = store.getCurrent();
  const database = project.database;

  const nav: OverviewNavActions = {
    jumpToTab: (tab) => jumpToTab(host, tab),
    jumpToSystemSection: (slug) => {
      requestSystemSection(slug);
      jumpToTab(host, "system");
    },
  };

  const statsRow = el("div", { class: "db-overview-stats" });
  for (const { collection, label } of STAT_COLLECTIONS) {
    const count = database[collection].length;
    statsRow.append(
      el("button", {
        class: "db-overview-stat",
        attrs: { type: "button", title: `해당 탭: ${label}` },
        dataset: { testid: `db-overview-stat-${collection}` },
        on: { click: () => jumpToTab(host, STAT_TAB[collection]) },
        children: [
          el("span", { class: "db-overview-stat-label", text: label }),
          el("span", { class: "db-overview-stat-count", text: String(count) }),
        ],
      }),
    );
  }

  // 무거운 계산(곡선/산점도/감지)은 첫 렌더 이후 idle callback 으로 주입한다.
  const charts = el("section", {
    class: "db-overview-charts",
    dataset: { testid: "db-overview-charts" },
  });

  const balanceDrawer = el("details", {
    class: "db-overview-balance-drawer",
    dataset: { testid: "db-overview-balance-drawer" },
    children: [
      el("summary", {
        class: "db-overview-balance-summary",
        dataset: { testid: "db-overview-balance-toggle" },
        children: [
          el("strong", { text: "밸런스 그래프 · 컬렉션 현황" }),
          el("span", { class: "db-overview-balance-hint", text: "성장 곡선 · 몬스터 산점도 · 9개 항목 바로가기" }),
        ],
      }),
      el("div", {
        class: "db-overview-balance-body",
        children: [statsRow, charts],
      }),
    ],
  });

  const overview = el("div", {
    class: "db-overview-game-pulse",
    dataset: { testid: "db-overview-game-pulse" },
    children: [
      renderIdentityHeader(project, nav),
      renderFirst10Storyboard(project, nav),
      renderCastAndEndingRow(project, nav),
      balanceDrawer,
    ],
  });

  host.append(overview);
  scheduleIdle(() => {
    if (!canInjectDashboard(charts, host)) return;
    const current = store.getCurrent();
    charts.append(
      renderCurveSection(partyPowerCurve(current)),
      renderScatterSection(enemyScatter(current)),
      renderIssuesSection(host, detectBalanceIssues(current)),
    );
  });
}

function renderIdentityHeader(project: ReturnType<typeof store.getCurrent>, nav: OverviewNavActions): HTMLElement {
  const resolution = resolvePlayResolution(project.system);
  const battleLabel = BATTLE_METHOD_LABELS[battleMethodOf(project)];

  return el("header", {
    class: "db-overview-hero",
    children: [
      el("div", {
        class: "db-overview-hero-top",
        children: [
          el("div", {
            class: "db-overview-identity",
            children: [
              el("span", { class: "db-overview-eyebrow", text: "게임 개요" }),
              el("h2", { attrs: { "data-i18n-skip": "" }, text: project.meta.title || "새 프로젝트" }),
            ],
          }),
          el("div", {
            class: "db-overview-rule-chips",
            attrs: { "aria-label": "핵심 실행 규칙" },
            children: [
              el("button", {
                class: "db-overview-rule-chip",
                attrs: { type: "button", title: "전투 화면 설정 열기" },
                on: { click: () => nav.jumpToTab("battleScreen") },
                text: `전투: ${battleLabel}`,
              }),
              el("button", {
                class: "db-overview-rule-chip",
                attrs: { type: "button", title: "화면 해상도 설정 열기" },
                on: { click: () => nav.jumpToSystemSection("display") },
                text: `화면: ${resolution.width}×${resolution.height}`,
              }),
            ],
          }),
          // 머리줄 「말로 고치기」가 같은 조수를 여는 하나뿐인 입구다 — 기존 계약 보존용 숨김 버튼.
          el("button", {
            class: "db-overview-assistant-cta db-overview-ai",
            text: "AI 조수에게 물어보기",
            attrs: { type: "button", title: "조수 열기", hidden: "" },
            dataset: { testid: "db-overview-ai" },
            on: { click: openDatabaseAiBar },
          }),
        ],
      }),
      el("div", {
        class: "db-overview-lore-strip",
        children: [
          renderCanonBanner(project, nav),
          renderCodexBanner(project, nav),
        ],
      }),
    ],
  });
}

function renderCanonBanner(project: ReturnType<typeof store.getCurrent>, nav: OverviewNavActions): HTMLElement {
  const authored = worldCanonHasContent(project.worldCanon);
  const canon = resolveWorldCanon(project.worldCanon);
  const tags: HTMLElement[] = [];
  if (authored) {
    for (const tone of canon.tones.slice(0, 3)) {
      tags.push(el("span", { class: "db-overview-lore-tag", text: WORLD_CANON_TONE_LABELS[tone] }));
    }
    if (canon.era) {
      tags.push(el("span", { class: "db-overview-lore-tag", attrs: { "data-i18n-skip": "" }, text: canon.era }));
    }
    for (const absence of canon.absences.slice(0, 2)) {
      tags.push(el("span", { class: "db-overview-lore-tag is-forbid", attrs: { "data-i18n-skip": "" }, text: `없는 것: ${absence}` }));
    }
  }

  return el("button", {
    class: `db-overview-lore-card db-overview-canon${authored ? "" : " is-slot"}`,
    attrs: { type: "button", title: "자료집 「세계 개요」 탭 열기" },
    dataset: { testid: "db-overview-canon" },
    on: { click: () => nav.jumpToTab("worldCanon") },
    children: [
      el("div", {
        class: "db-overview-lore-head",
        children: [
          el("span", { class: "db-overview-lore-kicker", text: "세계 개요" }),
          el("span", { class: "db-overview-stage-link", text: authored ? "편집 →" : "한 줄 적기 →" }),
        ],
      }),
      el("strong", {
        ...(authored ? { attrs: { "data-i18n-skip": "" } } : {}),
        text: authored ? (canon.name || "이름 없는 세계") : "이 세계를 적어 보세요",
      }),
      el("p", {
        ...(authored && canon.premise ? { attrs: { "data-i18n-skip": "" } } : {}),
        text: authored
          ? (canon.premise || "전제 한 줄을 적어 두면 조수가 이 톤에 맞춰 짓습니다")
          : "이름·전제·없는 것 — 조수는 이 한 장에 맞춰 만듭니다",
      }),
      ...(tags.length > 0 ? [el("div", { class: "db-overview-lore-tags", children: tags })] : []),
    ],
  });
}

function renderCodexBanner(project: ReturnType<typeof store.getCurrent>, nav: OverviewNavActions): HTMLElement {
  const entities = project.world?.entities ?? [];
  const sampleNames = entities.slice(0, 4).map((entity) => entity.name).filter(Boolean);
  return el("button", {
    class: `db-overview-lore-card db-overview-codex${entities.length > 0 ? "" : " is-slot"}`,
    attrs: { type: "button", title: "자료집 「설정집」 탭 열기" },
    dataset: { testid: "db-overview-codex" },
    on: { click: () => nav.jumpToTab("worldCodex") },
    children: [
      el("div", {
        class: "db-overview-lore-head",
        children: [
          el("span", { class: "db-overview-lore-kicker", text: "설정집" }),
          el("span", { class: "db-overview-stage-link", text: entities.length > 0 ? "열기 →" : "문서 쓰기 →" }),
        ],
      }),
      sampleNames.length > 0
        ? el("div", {
            class: "db-overview-lore-tags",
            children: sampleNames.map((name) =>
              el("span", { class: "db-overview-lore-tag", attrs: { "data-i18n-skip": "" }, text: name }),
            ),
          })
        : el("strong", { text: "인물·장소·사건 문서 적어 보기" }),
      el("p", { text: "개별 설정 문서 — AI가 읽는 범위는 설정집에서 조절합니다" }),
    ],
  });
}

// 지연 스케줄러: requestIdleCallback 우선 + setTimeout 안전망(run-once).
function scheduleIdle(callback: () => void): void {
  let ran = false;
  const run = (): void => {
    if (ran) return;
    ran = true;
    callback();
  };
  const win =
    typeof window === "undefined"
      ? undefined
      : (window as Window & { readonly requestIdleCallback?: (cb: () => void) => void });
  if (win?.requestIdleCallback) win.requestIdleCallback(run);
  setTimeout(run, IDLE_FALLBACK_MS);
}

function canInjectDashboard(charts: HTMLElement, host: HTMLElement): boolean {
  if (typeof document === "undefined") return false;
  if (!document.body.contains(charts)) return false;
  return host.contains(charts);
}

// --- 파티 전투력 곡선 (인라인 SVG 라인 차트) ---

function renderCurveSection(curve: readonly PartyPowerCurvePoint[]): HTMLElement {
  const section = el("section", { class: "db-overview-section" });
  section.append(el("h3", { class: "db-overview-section-title", text: "시작 파티 성장" }));
  section.append(
    el("div", {
      class: "db-overview-legend",
      dataset: { testid: "db-overview-curve-legend" },
      children: [
        el("span", { class: "db-overview-legend-hp", text: "체력" }),
        el("span", { class: "db-overview-legend-attack", text: "공격" }),
        el("span", { class: "db-overview-legend-note", text: "시작 파티 · 1–50레벨" }),
      ],
    }),
  );
  section.append(curveChart(curve));
  return section;
}

function curveChart(curve: readonly PartyPowerCurvePoint[]): SVGElement {
  const width = 520;
  const height = 220;
  const padLeft = 48;
  const padRight = 16;
  const padTop = 12;
  const padBottom = 32;
  const plotWidth = width - padLeft - padRight;
  const plotHeight = height - padTop - padBottom;
  const maxValue = Math.max(1, ...curve.map((point) => Math.max(point.hp, point.attack)));
  const yTickCount = 4;
  const xFor = (level: number): number => padLeft + ((level - 1) / Math.max(1, curve.length - 1)) * plotWidth;
  const yFor = (value: number): number => padTop + plotHeight - (value / maxValue) * plotHeight;

  const svg = svgElement("svg", {
    class: "db-overview-curve",
    viewBox: `0 0 ${width} ${height}`,
    preserveAspectRatio: "xMidYMid meet",
    "data-testid": "db-overview-curve",
    role: "img",
    "aria-label": "파티 전투력 곡선 (공격력·HP, Lv1-50)",
  });
  for (let index = 0; index <= yTickCount; index += 1) {
    const value = Math.round((maxValue * index) / yTickCount);
    const y = round2(yFor(value));
    svg.append(
      svgElement("line", {
        class: "db-overview-grid db-overview-grid-y",
        x1: String(padLeft),
        y1: String(y),
        x2: String(padLeft + plotWidth),
        y2: String(y),
      }),
    );
    svg.append(
      svgElement(
        "text",
        {
          class: "db-overview-axis-label db-overview-axis-label-y",
          x: String(padLeft - 8),
          y: String(y + 3),
          "text-anchor": "end",
        },
        String(value),
      ),
    );
  }
  for (let level = 5; level <= PARTY_CURVE_MAX_LEVEL; level += 5) {
    const x = round2(xFor(level));
    svg.append(
      svgElement("line", {
        class: "db-overview-grid db-overview-grid-x",
        x1: String(x),
        y1: String(padTop),
        x2: String(x),
        y2: String(padTop + plotHeight),
      }),
    );
  }
  for (const level of [1, 10, 20, 30, 40, 50]) {
    svg.append(
      svgElement(
        "text",
        {
          class: "db-overview-axis-label",
          x: String(round2(xFor(level))),
          y: String(height - 8),
          "text-anchor": "middle",
        },
        level === 1 ? "Lv1" : `Lv${level}`,
      ),
    );
  }
  svg.append(
    svgElement("path", {
      class: "db-overview-curve-attack",
      d: polylinePath(curve.map((point) => [xFor(point.level), yFor(point.attack)] as const)),
    }),
  );
  svg.append(
    svgElement("path", {
      class: "db-overview-curve-hp",
      d: polylinePath(curve.map((point) => [xFor(point.level), yFor(point.hp)] as const)),
    }),
  );
  return svg;
}

function polylinePath(points: readonly (readonly [number, number])[]): string {
  return points
    .map(([x, y], index) => `${index === 0 ? "M" : "L"}${round2(x)} ${round2(y)}`)
    .join(" ");
}

// --- 몬스터 HP vs 한 방 피해 산점도 ---

function renderScatterSection(points: readonly EnemyScatterPoint[]): HTMLElement {
  const section = el("section", { class: "db-overview-section" });
  section.append(el("h3", { class: "db-overview-section-title", text: "몬스터 HP vs 한 방 피해" }));
  if (points.length === 0) {
    section.append(
      el("div", {
        class: "empty-state empty-state--compact",
        dataset: { testid: "db-overview-scatter-empty" },
        text: "몬스터가 없어 산점도를 그릴 수 없습니다.",
      }),
    );
    return section;
  }
  section.append(
    el("div", {
      class: "db-overview-legend",
      dataset: { testid: "db-overview-scatter-legend" },
      children: [
        el("span", { class: "db-overview-legend-normal", text: "일반" }),
        el("span", { class: "db-overview-legend-boss", text: "보스" }),
        el("span", { class: "db-overview-legend-note", text: "x축 HP(로그) · y축 몬스터가 파티에 주는 피해" }),
      ],
    }),
  );
  section.append(scatterChart(points));
  return section;
}

function scatterChart(points: readonly EnemyScatterPoint[]): SVGElement {
  const width = 520;
  const height = 220;
  const padLeft = 48;
  const padRight = 16;
  const padTop = 12;
  const padBottom = 32;
  const plotWidth = width - padLeft - padRight;
  const plotHeight = height - padTop - padBottom;
  const logHp = points.map((point) => Math.log10(Math.max(1, point.hp)));
  const minLog = Math.min(...logHp);
  const maxLog = Math.max(...logHp);
  const logSpan = Math.max(1e-6, maxLog - minLog);
  const maxDps = Math.max(1, ...points.map((point) => point.dps));
  const yTickCount = 4;
  const xFor = (hp: number): number => padLeft + ((Math.log10(Math.max(1, hp)) - minLog) / logSpan) * plotWidth;
  const yFor = (dps: number): number => padTop + plotHeight - (dps / maxDps) * plotHeight;

  const svg = svgElement("svg", {
    class: "db-overview-scatter",
    viewBox: `0 0 ${width} ${height}`,
    preserveAspectRatio: "xMidYMid meet",
    "data-testid": "db-overview-scatter",
    role: "img",
    "aria-label": "몬스터 HP vs 몬스터가 파티에 주는 한 방 피해 산점도",
  });
  for (let index = 0; index <= yTickCount; index += 1) {
    const dps = Math.round((maxDps * index) / yTickCount);
    const y = round2(yFor(dps));
    svg.append(
      svgElement("line", {
        class: "db-overview-grid db-overview-grid-y",
        x1: String(padLeft),
        y1: String(y),
        x2: String(padLeft + plotWidth),
        y2: String(y),
      }),
    );
    svg.append(
      svgElement(
        "text",
        {
          class: "db-overview-axis-label db-overview-axis-label-y",
          x: String(padLeft - 8),
          y: String(y + 3),
          "text-anchor": "end",
        },
        String(dps),
      ),
    );
  }
  const xTickHps: number[] = (() => {
    if (logSpan < 0.05) return [Math.round(Math.pow(10, minLog))];
    const midLog = (minLog + maxLog) / 2;
    const raw = [
      Math.round(Math.pow(10, minLog)),
      Math.round(Math.pow(10, midLog)),
      Math.round(Math.pow(10, maxLog)),
    ];
    return [...new Set(raw)];
  })();
  for (const hp of xTickHps) {
    const x = round2(xFor(hp));
    svg.append(
      svgElement("line", {
        class: "db-overview-grid db-overview-grid-x",
        x1: String(x),
        y1: String(padTop),
        x2: String(x),
        y2: String(padTop + plotHeight),
      }),
    );
    svg.append(
      svgElement(
        "text",
        {
          class: "db-overview-axis-label",
          x: String(x),
          y: String(padTop + plotHeight + 14),
          "text-anchor": "middle",
        },
        String(hp),
      ),
    );
  }
  svg.append(
    svgElement("line", {
      class: "db-overview-grid db-overview-axis-line",
      x1: String(padLeft),
      y1: String(padTop + plotHeight),
      x2: String(padLeft + plotWidth),
      y2: String(padTop + plotHeight),
    }),
  );
  svg.append(
    svgElement("line", {
      class: "db-overview-grid db-overview-axis-line",
      x1: String(padLeft),
      y1: String(padTop),
      x2: String(padLeft),
      y2: String(padTop + plotHeight),
    }),
  );
  for (const point of points) {
    const dot = svgElement("circle", {
      class: point.isBoss ? "db-overview-scatter-dot db-overview-scatter-dot-boss" : "db-overview-scatter-dot",
      cx: String(round2(xFor(point.hp))),
      cy: String(round2(yFor(point.dps))),
      r: point.isBoss ? "6" : "5",
    });
    dot.append(
      svgElement(
        "title",
        {},
        `${point.name} — HP ${point.hp}, 한 방 피해 ${point.dps}, exp ${point.exp}, gold ${point.gold}`,
      ),
    );
    svg.append(dot);
  }
  return svg;
}

// --- 문제 감지 카드 ---

function renderIssuesSection(host: HTMLElement, issues: readonly BalanceIssue[]): HTMLElement {
  const section = el("section", { class: "db-overview-section" });
  section.append(el("h3", { class: "db-overview-section-title", text: "문제 감지" }));
  if (issues.length === 0) {
    section.append(
      el("div", {
        class: "empty-state empty-state--compact",
        dataset: { testid: "db-overview-issues-empty" },
        text: "감지된 밸런스 문제가 없습니다.",
      }),
    );
    return section;
  }
  for (const issue of issues) {
    section.append(issueCard(host, issue));
  }
  return section;
}

function issueCard(host: HTMLElement, issue: BalanceIssue): HTMLElement {
  const jumpTab = ISSUE_JUMP_TAB[issue.kind];
  const children: (Node | string)[] = [
    el("span", { class: "db-overview-issue-icon", children: [warningIcon()] }),
    el("div", {
      class: "db-overview-issue-body",
      children: [
        el("strong", { class: "db-overview-issue-title", text: issue.title }),
        el("p", { class: "db-overview-issue-detail", text: issue.detail }),
      ],
    }),
  ];
  if (jumpTab) {
    children.push(
      el("button", {
        class: "db-overview-issue-jump",
        text: `해당 탭: ${databaseTabLabel(jumpTab)}`,
        attrs: { type: "button" },
        dataset: { testid: `db-overview-issue-jump-${issue.kind}` },
        on: { click: () => jumpToTab(host, jumpTab) },
      }),
    );
  }
  return el("article", {
    class: "db-overview-issue",
    dataset: { testid: `db-overview-issue-${issue.kind}` },
    children,
  });
}

function jumpToTab(host: HTMLElement, tab: DatabaseTab): void {
  const panelRoot = databasePanelRootFrom(host);
  if (panelRoot) switchDatabaseActiveTab(tab, panelRoot);
}

function databasePanelRootFrom(node: HTMLElement | null): HTMLElement | null {
  if (!node) return null;
  const modalBody = node.closest(".database-modal-body");
  if (modalBody instanceof HTMLElement) return modalBody;
  let current: HTMLElement | null = node;
  while (current) {
    if (current.querySelector(".db-body") && !current.classList.contains("db-body")) return current;
    current = current.parentElement;
  }
  return null;
}

function openDatabaseAiBar(): void {
  document.querySelector<HTMLElement>("[data-testid='database-ai-toggle']")?.click();
}

function svgElement(tag: string, attrs: Record<string, string>, text?: string): SVGElement {
  const node = document.createElementNS(SVG_NS, tag) as SVGElement;
  for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, value);
  if (text !== undefined) node.textContent = text;
  return node;
}

function warningIcon(): SVGElement {
  const svg = svgElement("svg", {
    class: "db-overview-warning-icon",
    viewBox: "0 0 16 16",
    width: "16",
    height: "16",
    "aria-hidden": "true",
  });
  svg.append(svgElement("path", { d: "M8 1.5 L15 14 H1 Z", fill: "currentColor" }));
  return svg;
}

function round2(value: number): number {
  return Math.round(value * 100) / 100;
}
