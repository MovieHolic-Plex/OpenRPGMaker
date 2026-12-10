// editor/panels/combatStudio/combatStudioArchTab.ts
// 전투 스튜디오 1번 고정 탭: 「엔진 조합 & 맵별 전투 배정표」
// - 4중으로 찢어져 있던 전투 스위치를 단일 허브로 통합
// - 주 엔진(택1)과 하이브리드 보조 모듈(RTS 다진영 · 8×6 격자 SRPG) 다중 ON 분리
// - 전 맵 전투 배정 매트릭스 표로 맵별 actionCombat 누락 원천 차단

import { recordProjectSnapshot } from "@/editor/mapEditHistory";
import { selectEditorMap } from "@/editor/mapSelection";
import { renderBattleMethodVisualThumb } from "@/editor/panels/databaseBattleVisualCards";
import { toggleSwitch } from "@/editor/panels/databaseControls";
import { applyBattleMethod, BATTLE_METHOD_LABELS, battleMethodOf, type BattleMethod } from "@/project/battleMethod";
import { store } from "@/project/store";
import type { GameMap } from "@/project/types";
import { el } from "@/util/dom";
import { toast } from "@/util/toast";
import {
  countProjectTacticsEvents,
  isRtsAddonEnabled,
  isSrpgAddonEnabled,
  setCombatStudioAddonEnabled,
  type CombatStudioSectionId,
} from "./combatStudioState";

const ENGINE_SPECS: readonly {
  readonly id: BattleMethod;
  readonly tag: string;
  readonly desc: string;
  readonly pluggedTabs: string;
}[] = [
  {
    id: "side",
    tag: "클래식 JRPG",
    desc: "파티 대열과 커맨드 창으로 싸우는 정통 턴제·ATB. 속도 게이지·적 그룹 웨이브·연계기 중심.",
    pluggedTabs: "장착 모듈: 적 그룹 · 전투 명령 · 도트 연출",
  },
  {
    id: "monster",
    tag: "포획 · Gen1",
    desc: "1:1 야생/트레이너 대치, 속성 상성표, 포획볼 확률과 종족 진화 트리·기술 PP를 사용합니다.",
    pluggedTabs: "장착 모듈: 포획 종족 도감 · 대치 연출",
  },
  {
    id: "fieldCommand",
    tag: "심리스 전술",
    desc: "화면 전환 없이 실제 맵 위에서 반경 이동·기둥 엄폐·수면 감전 지형 연쇄로 싸웁니다.",
    pluggedTabs: "장착 모듈: 반경 이동 · 지형 연쇄 규칙",
  },
  {
    id: "action",
    tag: "실시간 2D",
    desc: "무기 스윙 호, 회피 무적, 패링 카운터, 보스 체간 BREAK와 F8 실시간 손맛 튜너로 직접 교전합니다.",
    pluggedTabs: "장착 모듈: 무기·스킬 손맛(F8) · 보스 타임라인",
  },
];

function countMapCombatEntities(map: GameMap): { readonly enemies: number; readonly factionUnits: number } {
  let enemies = 0;
  let factionUnits = 0;
  for (const ev of map.events) {
    for (const p of ev.pages ?? []) {
      if (p.actionEnemy) enemies += 1;
      if (p.actionEnemy?.factionId) factionUnits += 1;
    }
  }
  enemies += map.fieldSpawns?.length ?? 0;
  return { enemies, factionUnits };
}

export function renderCombatStudioArchTab(
  host: HTMLElement,
  callbacks: {
    readonly onStructureChange: () => void;
    readonly onNavigateSection: (section: CombatStudioSectionId) => void;
    readonly onCloseForPlay: () => void;
  },
): void {
  const project = store.getCurrent();
  const currentMethod = battleMethodOf(project);
  const rtsOn = isRtsAddonEnabled(project);
  const srpgOn = isSrpgAddonEnabled(project);
  const tacticsSummary = countProjectTacticsEvents(project);

  // 1. Primary Engine Cards
  const engineCards = ENGINE_SPECS.map((spec) => {
    const selected = spec.id === currentMethod;
    const thumb = renderBattleMethodVisualThumb(spec.id, project);
    thumb.style.borderRadius = "6px";
    return el("button", {
      class: `db-cs-engine-card${selected ? " is-selected" : ""}`,
      attrs: { type: "button", "aria-pressed": String(selected) },
      dataset: { testid: `cs-primary-engine-${spec.id}` },
      children: [
        thumb,
        el("div", {
          class: "db-cs-engine-card-title",
          children: [
            el("span", { text: BATTLE_METHOD_LABELS[spec.id] }),
            el("span", { class: `db-cs-badge${selected ? " is-accent" : ""}`, text: selected ? "✓ 주 엔진" : spec.tag }),
          ],
        }),
        el("p", { class: "db-cs-engine-card-desc", text: spec.desc }),
        el("div", { class: `db-cs-badge${selected ? " is-accent" : ""}`, text: spec.pluggedTabs }),
      ],
      on: {
        click: () => {
          if (selected) return;
          recordProjectSnapshot();
          store.update((draft) => {
            applyBattleMethod(draft, spec.id);
            if (spec.id === "action") {
              draft.system.actionCombat = { ...(draft.system.actionCombat ?? {}), enabled: true };
              // 액션 맵이 하나도 없다면 시작 맵을 자동으로 켜서 턴제 추락을 예방한다.
              const hasAnyActionMap = Object.values(draft.maps).some((m) => m.actionCombat === true);
              if (!hasAnyActionMap && draft.maps[draft.startMapId]) {
                draft.maps[draft.startMapId]!.actionCombat = true;
              }
            }
          }, { scope: "system", label: `주 전투 엔진 전환: ${BATTLE_METHOD_LABELS[spec.id]}` });
          toast(`주 전투 엔진을 「${BATTLE_METHOD_LABELS[spec.id]}」으로 전환했습니다`, "ok");
          callbacks.onStructureChange();
        },
      },
    });
  });

  const primaryCard = el("section", {
    class: "db-cs-card",
    dataset: { testid: "cs-primary-engine-card" },
    children: [
      el("div", {
        class: "db-cs-card-head",
        children: [
          el("div", {
            children: [
              el("h2", {
                class: "db-cs-card-title",
                children: [
                  el("span", { text: "① 주 전투 엔진 선택" }),
                  el("span", { class: "db-cs-badge is-accent", text: "필드·기본 조우 방식 1종" }),
                ],
              }),
              el("p", {
                class: "db-cs-card-sub",
                text: "선택한 주 전투 엔진에 맞춰 좌측 스튜디오 레일과 몬스터·스킬 편집 렌즈가 즉시 재조립됩니다.",
              }),
            ],
          }),
          el("span", { class: "db-cs-badge", text: "단일 전투 진실 공급원" }),
        ],
      }),
      el("div", { class: "db-cs-engine-grid", children: engineCards }),
    ],
  });

  // 2. Hybrid Add-on Modules
  const rtsCard = el("div", {
    class: `db-cs-addon-card${rtsOn ? " is-on" : ""}`,
    children: [
      el("div", {
        children: [
          el("div", {
            class: "db-cs-engine-card-title",
            children: [
              el("span", { class: "db-cs-badge is-warn", text: "RTS" }),
              el("span", { text: "다진영 자율 교전 · 외교 모듈" }),
            ],
          }),
          el("p", {
            class: "db-cs-card-sub",
            text: "맵 위에서 적대 진영 NPC끼리 플레이어 개입 없이 시야 내 실시간 추격·동맹 엄호합니다. 좌측 [🚩 RTS 다진영 외교] 탭이 장착됩니다.",
          }),
        ],
      }),
      toggleSwitch("모듈 장착", "db-cs-toggle-addon-rts", rtsOn, (checked) => {
        setCombatStudioAddonEnabled("rts", checked);
        callbacks.onStructureChange();
      }),
    ],
  });

  const srpgCard = el("div", {
    class: `db-cs-addon-card${srpgOn ? " is-on" : ""}`,
    children: [
      el("div", {
        children: [
          el("div", {
            class: "db-cs-engine-card-title",
            children: [
              el("span", { class: "db-cs-badge is-accent", text: "SRPG" }),
              el("span", { text: `8×6 전술 격자 교전 모듈${tacticsSummary.count > 0 ? ` (이벤트 ${tacticsSummary.count}건 연결됨)` : ""}` }),
            ],
          }),
          el("p", {
            class: "db-cs-card-sub",
            text: "주 엔진을 덮어쓰지 않고 공성전·특수 보스 이벤트에서만 8×6 격자 전장으로 전환합니다. 좌측 [♟ 8×6 격자 SRPG] 탭이 장착됩니다.",
          }),
        ],
      }),
      toggleSwitch("모듈 장착", "db-cs-toggle-addon-srpg", srpgOn, (checked) => {
        setCombatStudioAddonEnabled("srpg", checked);
        callbacks.onStructureChange();
      }),
    ],
  });

  const hybridCard = el("section", {
    class: "db-cs-card",
    dataset: { testid: "cs-hybrid-addons-card" },
    children: [
      el("div", {
        class: "db-cs-card-head",
        children: [
          el("div", {
            children: [
              el("h2", {
                class: "db-cs-card-title",
                children: [
                  el("span", { text: "② 하이브리드 보조 · 이벤트 교전 모듈" }),
                  el("span", { class: "db-cs-badge is-ok", text: "다중 장착 허용" }),
                ],
              }),
              el("p", {
                class: "db-cs-card-sub",
                text: "주 전투를 유지한 채 자율 진영전이나 이벤트 격자 전술전 워크벤치를 한 스튜디오에 함께 꽂아 씁니다.",
              }),
            ],
          }),
        ],
      }),
      el("div", { class: "db-cs-addon-grid", children: [rtsCard, srpgCard] }),
    ],
  });

  // 3. Per-Map Combat Assignment Matrix
  const maps = Object.values(project.maps);
  const mapRows = maps.map((map) => {
    const counts = countMapCombatEntities(map);
    const isActionMap = currentMethod === "action" && project.system.actionCombat?.enabled === true && map.actionCombat === true;
    const isFieldMap = currentMethod === "fieldCommand" && project.system.fieldCommand?.enabled === true;

    const modeCell = currentMethod === "action"
      ? el("button", {
          class: `db-cs-btn${isActionMap ? " is-primary" : ""}`,
          attrs: { type: "button" },
          dataset: { testid: `cs-map-toggle-action-${map.id}` },
          text: isActionMap ? "⚡ 실시간 액션 ON" : "안전/비액션 (클릭해 켜기)",
          on: {
            click: () => {
              recordProjectSnapshot();
              store.update((draft) => {
                const target = draft.maps[map.id];
                if (!target) return;
                const nextVal = !target.actionCombat;
                target.actionCombat = nextVal;
                if (nextVal) {
                  draft.system.actionCombat = { ...(draft.system.actionCombat ?? {}), enabled: true };
                }
              }, { scope: "map", mapId: map.id, label: `${map.name} 액션 전투 전환` });
              callbacks.onStructureChange();
            },
          },
        })
      : el("span", {
          class: `db-cs-badge${isFieldMap ? " is-accent" : " is-ok"}`,
          text: isFieldMap ? "🎯 심리스 현장 전술" : `📋 ${BATTLE_METHOD_LABELS[currentMethod]}`,
        });

    const alliesBadge = currentMethod === "action"
      ? el("span", {
          class: `db-cs-badge${project.system.actionCombat?.allies ? " is-ok" : ""}`,
          text: project.system.actionCombat?.allies ? "동료 AI ON (V)" : "단독 조작",
        })
      : el("span", { class: "db-cs-badge", text: "파티 편성 따름" });

    const rtsBadge = rtsOn
      ? el("span", {
          class: `db-cs-badge${counts.factionUnits > 0 || counts.enemies > 1 ? " is-warn" : ""}`,
          text: counts.enemies > 0 ? `🚩 자율 교전 가능 (${counts.enemies}기)` : "비전투 구역",
        })
      : el("span", { class: "db-cs-badge", text: "꺼짐" });

    const testBtn = el("button", {
      class: "db-cs-btn",
      attrs: { type: "button" },
      dataset: { testid: `cs-map-play-${map.id}` },
      text: "▶ 이 맵 시험 실행",
      on: {
        click: () => {
          selectEditorMap(map.id);
          const sx = map.id === project.startMapId ? project.startPos.x : Math.floor(map.width / 2);
          const sy = map.id === project.startMapId ? project.startPos.y : Math.floor(map.height / 2);
          callbacks.onCloseForPlay();
          void import("@/editor/panels/testPlayModal").then(({ openTestPlayModal }) => {
            void openTestPlayModal({ mapId: map.id, x: sx, y: sy });
          });
        },
      },
    });

    return el("tr", {
      children: [
        el("td", {
          children: [
            el("strong", { text: map.name || map.id }),
            el("span", { class: "db-cs-card-sub", text: ` (${map.width}×${map.height})` }),
          ],
        }),
        el("td", { children: [modeCell] }),
        el("td", { children: [rtsBadge] }),
        el("td", { children: [alliesBadge] }),
        el("td", { text: counts.enemies > 0 ? `필드 적 ${counts.enemies}기` : "배치된 적 없음" }),
        el("td", { children: [testBtn] }),
      ],
    });
  });

  const syncAllMapsBtn = currentMethod === "action"
    ? el("button", {
        class: "db-cs-btn is-primary",
        attrs: { type: "button" },
        dataset: { testid: "cs-sync-all-maps-action" },
        text: "전 맵 실시간 액션 일괄 활성화",
        on: {
          click: () => {
            recordProjectSnapshot();
            store.update((draft) => {
              draft.system.actionCombat = { ...(draft.system.actionCombat ?? {}), enabled: true };
              for (const m of Object.values(draft.maps)) {
                m.actionCombat = true;
              }
            }, { scope: "system", label: "전 맵 실시간 액션 일괄 활성화" });
            toast(`전체 ${maps.length}개 맵에 실시간 액션을 활성화했습니다`, "ok");
            callbacks.onStructureChange();
          },
        },
      })
    : null;

  const matrixCard = el("section", {
    class: "db-cs-card",
    dataset: { testid: "cs-map-combat-matrix-card" },
    children: [
      el("div", {
        class: "db-cs-card-head",
        children: [
          el("div", {
            children: [
              el("h2", {
                class: "db-cs-card-title",
                children: [
                  el("span", { text: "③ 맵별 전투 배정 매트릭스" }),
                  el("span", { class: "db-cs-badge is-ok", text: "맵 추락 사고 방지" }),
                ],
              }),
              el("p", {
                class: "db-cs-card-sub",
                text: "시스템 스위치만 켜고 개별 맵 설정을 빠뜨려 턴제로 추락하던 문제를 막기 위해 전체 맵의 전투 상태를 한 표에서 관리합니다.",
              }),
            ],
          }),
          ...(syncAllMapsBtn ? [syncAllMapsBtn] : []),
        ],
      }),
      el("table", {
        class: "db-cs-table",
        children: [
          el("thead", {
            children: [
              el("tr", {
                children: [
                  el("th", { text: "맵 이름 (크기)" }),
                  el("th", { text: "적용 전투 엔진" }),
                  el("th", { text: "RTS 자율 교전" }),
                  el("th", { text: "동료 참가" }),
                  el("th", { text: "배치된 적" }),
                  el("th", { text: "즉시 검증" }),
                ],
              }),
            ],
          }),
          el("tbody", { children: mapRows }),
        ],
      }),
    ],
  });

  host.replaceChildren(primaryCard, hybridCard, matrixCard);
}
