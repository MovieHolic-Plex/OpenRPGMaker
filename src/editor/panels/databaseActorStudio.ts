import { parameterValueAtLevel } from "@/project/actorModel";
import { resolveActorAppearance } from "@/project/characterAppearances";
import type { ActorRecord, Project } from "@/project/types";
import { el } from "@/util/dom";
import { recordListThumbnail } from "@/editor/panels/databaseRecordThumbnails";
import type { ActorListFilter } from "@/editor/panels/databaseRecordViewSession";

type ActorStudioListOptions = {
  readonly actors: readonly ActorRecord[];
  readonly filteredActors: readonly ActorRecord[];
  readonly selectedId: string | undefined;
  readonly project: Project;
  readonly search: HTMLElement;
  readonly footer: HTMLElement;
  readonly toolbar: HTMLElement;
  readonly onSelect: (actorId: string) => void;
  readonly onPickFace?: (actorId: string) => void;
  readonly filter?: ActorListFilter;
  readonly onFilterChange?: (filter: ActorListFilter) => void;
  readonly onSwitchToGallery?: () => void;
};

export function actorMatchesListFilter(actor: ActorRecord, filter: ActorListFilter, project: Project): boolean {
  if (filter === "all") return true;
  if (filter === "party") return project.system.startActorIds.includes(actor.id);
  if (filter === "no-face") return !resolveActorAppearance(project, actor).faceResourceId;
  const charset = resolveActorAppearance(project, actor).characterResourceId ?? "";
  const isCreature = /-(?:monster\d*|animal|vehicles)(?:$|-)/u.test(charset);
  if (filter === "creature") return isCreature;
  return !isCreature;
}

const ACTOR_FILTER_SPECS: readonly { readonly id: ActorListFilter; readonly label: string }[] = [
  { id: "all", label: "전체" },
  { id: "party", label: "시작 파티" },
  { id: "no-face", label: "초상화 없음" },
  { id: "humanoid", label: "인간형" },
  { id: "creature", label: "몬스터·탈것" },
];

export function renderActorFilterChips(
  actors: readonly ActorRecord[],
  project: Project,
  activeFilter: ActorListFilter,
  onFilterChange: (filter: ActorListFilter) => void
): HTMLElement {
  return el("div", {
    class: "db-actor-filter-chips",
    attrs: { role: "group", "aria-label": "주인공 빠른 필터" },
    dataset: { testid: "db-actor-filter-chips" },
    children: ACTOR_FILTER_SPECS.map((spec) => {
      const count = actors.filter((actor) => actorMatchesListFilter(actor, spec.id, project)).length;
      const active = activeFilter === spec.id;
      return el("button", {
        class: `db-actor-filter-chip${active ? " active" : ""}`,
        text: `${spec.label} ${count}`,
        attrs: { type: "button", "aria-pressed": String(active) },
        dataset: { testid: `db-actor-filter-${spec.id}` },
        on: { click: () => onFilterChange(spec.id) },
      });
    }),
  });
}

export type ActorStudioList = {
  readonly pane: HTMLElement;
  readonly rows: ReadonlyMap<string, HTMLElement>;
  readonly scrollRegion: HTMLElement;
};

const NUMBER_FORMAT = new Intl.NumberFormat("ko-KR", { maximumFractionDigits: 0 });

/** 레벨·HP·맵 표시 열. 캐릭터·직업 열은 항상 둔다. */
type OptionalActorColumn = "level" | "hp" | "map";

/**
 * 모든 주인공이 같은 값을 가진 열은 숨긴다. 기본 프로젝트는 여섯 명 전부 `1 · 514 · 보임` 이라
 * 목록 폭의 절반이 서로 구별해 주지 못하는 숫자였다(2026-09-23 파티 UX 검토). 판정은 검색
 * 결과가 아니라 **전체** 주인공으로 한다 — 검색할 때마다 열이 생겼다 사라지면 안 된다.
 */
export function visibleActorColumns(actors: readonly ActorRecord[]): ReadonlySet<OptionalActorColumn> {
  const varies = (value: (actor: ActorRecord) => string | number): boolean =>
    new Set(actors.map(value)).size > 1;
  const columns = new Set<OptionalActorColumn>();
  if (varies((actor) => actor.initialLevel)) columns.add("level");
  if (varies((actor) => parameterValueAtLevel(actor.parameterCurves.maxHp, actor.initialLevel))) columns.add("hp");
  if (varies((actor) => String(actor.characterTransparent))) columns.add("map");
  return columns;
}

export function renderActorStudioList(options: ActorStudioListOptions): ActorStudioList {
  const rows = new Map<string, HTMLElement>();
  const classNames = new Map(options.project.database.classes.map((record) => [record.id, record.name]));
  const columns = visibleActorColumns(options.actors);
  const startParty = new Set(options.project.system.startActorIds);
  const table = el("div", {
    class: "db-list db-actor-studio-table",
    // 행을 고를 수 있는 표라서 role=grid 다 — role=table 의 행은 aria-selected 를 갖지 못한다.
    attrs: { role: "grid", "aria-label": "주인공 데이터 표" },
    dataset: { columnCount: String(1 + columns.size) },
    children: [
      el("div", {
        class: "db-actor-table-row db-actor-table-header",
        attrs: { role: "row" },
        dataset: { testid: "db-actor-table-header" },
        children: [
          tableCell("캐릭터", "columnheader"),
          ...(columns.has("level") ? [tableCell("레벨", "columnheader")] : []),
          ...(columns.has("hp") ? [tableCell("HP", "columnheader")] : []),
          ...(columns.has("map") ? [tableCell("맵 표시", "columnheader")] : []),
        ],
      }),
    ],
  });

  for (const actor of options.filteredActors) {
    const row = actorRow(
      actor,
      classNames.get(actor.classId) ?? "미지정",
      actor.id === options.selectedId,
      options.project,
      columns,
      startParty.has(actor.id),
      options.onPickFace ? () => options.onPickFace!(actor.id) : undefined
    );
    row.addEventListener("click", () => {
      if (actor.id === options.selectedId && row.classList.contains("active")) return;
      for (const candidate of rows.values()) candidate.classList.remove("active");
      row.classList.add("active");
      options.onSelect(actor.id);
    });
    rows.set(actor.id, row);
    table.append(row);
  }

  // roving tabindex: 표는 Tab 정지점 하나(선택 행, 없으면 첫 행)이고 행 이동은 방향키로 한다.
  const rowList = [...rows.values()];
  const setTabStop = (stop: HTMLElement | undefined): void => {
    for (const candidate of rowList) candidate.tabIndex = candidate === stop ? 0 : -1;
  };
  setTabStop((options.selectedId ? rows.get(options.selectedId) : undefined) ?? rowList[0]);
  for (const row of rowList) row.addEventListener("click", () => setTabStop(row));
  table.addEventListener("keydown", (event) => {
    const current = rowList.indexOf(document.activeElement as HTMLElement);
    if (current < 0) return;
    const next = event.key === "ArrowDown" ? current + 1
      : event.key === "ArrowUp" ? current - 1
      : event.key === "Home" ? 0
      : event.key === "End" ? rowList.length - 1
      : -1;
    if (next < 0 || next >= rowList.length) return;
    event.preventDefault();
    setTabStop(rowList[next]);
    rowList[next].focus();
  });

  if (options.filteredActors.length === 0) {
    table.append(el("p", { class: "db-actor-table-empty", text: "검색 조건에 맞는 주인공이 없습니다." }));
  }

  const activeFilter = options.filter ?? "all";
  const filterRow = options.onFilterChange && (options.actors.length > 1 || activeFilter !== "all")
    ? renderActorFilterChips(options.actors, options.project, activeFilter, options.onFilterChange)
    : null;

  const galleryToggle = options.onSwitchToGallery
    ? el("button", {
        class: "db-actor-gallery-toggle",
        text: "격자",
        attrs: { type: "button", title: "초상화 격자 보기로 전환" },
        dataset: { testid: "db-actor-view-gallery" },
        on: { click: options.onSwitchToGallery },
      })
    : null;

  return {
    pane: el("section", {
      class: "oprn-record-list-pane db-studio-table-pane",
      dataset: { testid: "db-actor-studio" },
      // 목록 제목(「주인공」)은 두지 않는다 — 레일·크럼·보기 줄이 이미 같은 낱말을 말한다(V-database-25).
      // 개수와 검색을 한 줄에 둬 좁은 창에서도 목록이 높이를 쓴다(J-p7-small-window-01).
      children: [
        el("div", {
          class: "db-actor-studio-tools",
          children: [
            el("div", {
              class: "db-actor-studio-tools-row",
              children: [
                options.search,
                ...(galleryToggle ? [galleryToggle] : []),
                el("span", {
                  class: "db-actor-studio-count",
                  text: options.filteredActors.length !== options.actors.length
                    ? `${options.filteredActors.length}/${options.actors.length}명`
                    : `${options.actors.length}명`,
                }),
              ],
            }),
            ...(filterRow ? [filterRow] : []),
          ],
        }),
        table,
        options.footer,
        options.toolbar,
      ],
    }),
    rows,
    scrollRegion: table,
  };
}

function actorRow(
  actor: ActorRecord,
  className: string,
  selected: boolean,
  project: Project,
  columns: ReadonlySet<OptionalActorColumn>,
  inStartParty: boolean,
  onPickFace?: () => void
): HTMLElement {
  const initialHp = parameterValueAtLevel(actor.parameterCurves.maxHp, actor.initialLevel);
  const thumbnail = recordListThumbnail("actors", actor, project, 36)
    ?? el("span", { class: "db-actor-avatar-fallback", text: actor.name.slice(0, 1) || "?" });
  if (onPickFace) {
    thumbnail.classList.add("db-actor-thumb-pickable");
    thumbnail.title = `${actor.name} · 더블클릭하여 초상화 변경`;
    thumbnail.dataset.testid = `db-actor-row-face-${actor.id}`;
    thumbnail.addEventListener("dblclick", (event) => {
      event.preventDefault();
      event.stopPropagation();
      onPickFace();
    });
  }
  return el("button", {
    class: `db-list-row db-actor-table-row${selected ? " active" : ""}`,
    // 선택 상태를 CSS 클래스로만 알리면 보조기술이 못 읽는다. 다른 레코드 목록은
    // databaseRecordViews.ts 에서 aria-pressed 를 세우지만, 여기는 role=row 이므로
    // 유효한 상태 속성은 aria-selected 다.
    attrs: { role: "row", type: "button", "aria-selected": String(selected), title: `${actor.name} · ${className} · ID: ${actor.id}` },
    dataset: { recordId: actor.id, testid: `db-record-row-${actor.id}` },
    children: [
      el("span", {
        class: "db-actor-identity-cell",
        attrs: { role: "gridcell" },
        children: [
          thumbnail,
          el("span", {
            class: "db-actor-name-stack",
            children: [
              el("strong", { class: "db-list-name", text: actor.name }),
              el("small", {
                children: [
                  actorSubLabel(actor, className),
                  ...(inStartParty
                    ? [el("span", { class: "db-actor-party-mark", text: "시작 파티", dataset: { testid: `db-actor-party-mark-${actor.id}` } })]
                    : []),
                ],
              }),
            ],
          }),
        ],
      }),
      ...(columns.has("level") ? [tableCell(String(actor.initialLevel), "gridcell", "numeric")] : []),
      ...(columns.has("hp") ? [tableCell(NUMBER_FORMAT.format(initialHp), "gridcell", "numeric")] : []),
      // 맵 표시: 기본값(보임)까지 초록 알약으로 그리면 모든 행에 같은 뱃지가 도배돼
      // 정작 예외인 "투명"이 눈에 안 띈다 — 예외일 때만 뱃지를 세운다.
      ...(columns.has("map")
        ? [el("span", {
            class: `db-actor-status${actor.characterTransparent ? " is-hidden" : " is-default"}`,
            attrs: { role: "gridcell" },
            text: actor.characterTransparent ? "투명" : "보임",
          })]
        : []),
    ],
  });
}

// `role="grid"` 의 행이 소유하는 셀 역할은 `gridcell` 이다 — `cell` 은 `role="table"` 전용이라
// 대화형 그리드 안에서는 매핑이 어긋난다(ARIA 1.2). 헤더는 `columnheader` 그대로 맞다.
function tableCell(text: string, role: "gridcell" | "columnheader", className = ""): HTMLElement {
  return el("span", { class: className, attrs: { role }, text });
}

// 목록 두 번째 줄 — 칭호가 있으면 칭호, 없으면 시작 레벨. 내부 id(#actor_hero)는 목록에 노출하지 않는다
// (이름과 섞여 보여 노이즈였다 — 2026-10 UI/UX VQA F14). id 는 행 title 과 상세 「ID」 줄에 남는다.
// 예제 데이터의 칭호는 빈 문자열 대신 "없음"/"-" 같은 자리표시 값으로 들어오는 경우가 있어
// 그대로 쓰면 목록에 "없음"이 칭호처럼 박힌다 — 자리표시 값은 칭호 없음으로 취급한다.
const NICKNAME_PLACEHOLDERS: ReadonlySet<string> = new Set(["없음", "-", "—", "미정", "무", "None"]);

// 직업은 따로 열을 두지 않는다 — 기본 예제는 거의 모두 이름과 직업이 같아(「수호자 / 수호자」) 행마다 같은 사실이
// 두 번 보였다(V-database-23). 이름과 다를 때만 둘째 줄 앞에 붙인다. 전체 직업은 상세 「시작 직업」에 있다.
function actorSubLabel(actor: ActorRecord, className: string): string {
  const nickname = (actor.nickname ?? "").trim();
  const base = nickname.length > 0 && !NICKNAME_PLACEHOLDERS.has(nickname) ? nickname : `Lv ${actor.initialLevel}`;
  return className && className !== actor.name && className !== "미지정" ? `${className} · ${base}` : base;
}
