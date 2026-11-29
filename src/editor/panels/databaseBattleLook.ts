/**
 * 자료집 「전투 화면」 탭의 화면 분위기(system.battleLook) 편집 UI.
 *
 * - 측면 파티: 카테고리 탭(고전 도트 · 고급 · 판타지 · 현대 · 연출형) + 1줄 4종 프리셋 썸네일 + 접이식 「배치 · 창 · 색 직접 조절」(6축 + HUD 3토글).
 * - 몬스터 대치: 1줄 4종 전용 분위기(다크 사선 · 클래식 도트 · 화이트 글래스 · 판타지 금테) + 접이식 「글꼴 · 강조색 직접 조절」.
 */
import { el } from "@/util/dom";
import { field } from "@/editor/panels/databaseControls";
import { BATTLE_SKINS, resolveSkinId } from "@/battle/skins/registry";
import {
  BATTLE_LOOK_COMMAND_IDS,
  BATTLE_LOOK_COMMAND_LABELS,
  BATTLE_LOOK_FIELD_IDS,
  BATTLE_LOOK_FIELD_LABELS,
  BATTLE_LOOK_GROUP_LABELS,
  BATTLE_LOOK_PARTY_IDS,
  BATTLE_LOOK_PARTY_LABELS,
  BATTLE_LOOK_PRESET_IDS,
  BATTLE_LOOK_PRESETS,
  BATTLE_LOOK_WINDOW_FONTS,
  BATTLE_LOOK_WINDOW_IDS,
  BATTLE_LOOK_WINDOW_LABELS,
  MONSTER_BATTLE_THEME_IDS,
  MONSTER_BATTLE_THEMES,
  battleLookForPreset,
  isBattleAccentColor,
  patchBattleLook,
  resolveBattleLook,
  type BattleLookPreset,
  type BattleLookPresetId,
  type BattleLookSettings,
  type MonsterBattleThemeId,
} from "@/project/battleLook";
import { FONT_REGISTRY, isFontFamilyId, type FontFamilyId } from "@/project/fontRegistry";
import type { Project } from "@/project/types";

type SystemUpdate = (mutator: (draft: Project) => void) => void;
type LookGroup = BattleLookPreset["group"];

const LOOK_GROUPS = Object.keys(BATTLE_LOOK_GROUP_LABELS) as LookGroup[];

let selectedGroup: LookGroup | undefined;
let lastPresetId: BattleLookPresetId | undefined;
let lookDetailsOpen = false;

export function battleLookThumbnailUrl(preset: BattleLookPresetId): string {
  return `${import.meta.env.BASE_URL}assets/battle-look/${preset}.jpg`;
}

export function monsterBattleLookThumbnailUrl(theme: MonsterBattleThemeId): string {
  return `${import.meta.env.BASE_URL}assets/battle-look/monster-${theme}.jpg`;
}

function fontAndAccentControls(
  saved: BattleLookSettings,
  presetFont: FontFamilyId | undefined,
  accent: string | undefined,
  patch: (value: Partial<BattleLookSettings>) => void,
): HTMLElement[] {
  const fontSelect = el("select", { dataset: { testid: "db-battle-look-font" } }) as HTMLSelectElement;
  fontSelect.append(el("option", {
    text: `기본 (${presetFont ? FONT_REGISTRY.find((entry) => entry.id === presetFont)?.label ?? presetFont : "프로젝트 픽셀 글꼴"})`,
    attrs: { value: "" },
  }));
  for (const entry of FONT_REGISTRY) fontSelect.append(el("option", { text: entry.label, attrs: { value: entry.id } }));
  fontSelect.value = saved.font && isFontFamilyId(saved.font) ? saved.font : "";
  fontSelect.addEventListener("change", () => patch({ font: isFontFamilyId(fontSelect.value) ? fontSelect.value : undefined }));

  const accentSaved = isBattleAccentColor(accent) ? accent : undefined;
  const usesDefault = el("input", { attrs: { type: "checkbox", "aria-label": "꾸밈 기본 강조색" }, dataset: { testid: "db-battle-look-accent-default" } }) as HTMLInputElement;
  usesDefault.checked = !accentSaved;
  const color = el("input", { attrs: { type: "color", id: "db-battle-look-accent-color" }, dataset: { testid: "db-battle-look-accent" } }) as HTMLInputElement;
  color.value = accentSaved ?? "#d9b86c";
  color.disabled = !accentSaved;
  const applyAccent = (): void => {
    color.disabled = usesDefault.checked;
    patch({ accent: usesDefault.checked || !isBattleAccentColor(color.value) ? undefined : color.value.toLowerCase() });
  };
  usesDefault.addEventListener("change", applyAccent);
  color.addEventListener("change", applyAccent);

  return [
    field("전투 글꼴", fontSelect),
    el("div", { class: "db-field", children: [
      el("span", { children: [el("label", { text: "강조색", attrs: { for: color.id } })] }),
      el("div", { class: "db-battle-look-accent-row", children: [
        color,
        el("label", { class: "db-checkbox-field", children: [usesDefault, "기본"] }),
      ] }),
    ] }),
  ];
}

export function battleLookFields(project: Project, updateSystem: SystemUpdate, rerender: () => void): HTMLElement[] {
  const look = resolveBattleLook(project.system.battleLook);
  const saved: BattleLookSettings = project.system.battleLook ?? {};
  const commit = (next: (current: BattleLookSettings | undefined) => BattleLookSettings | undefined): void => {
    updateSystem((draft) => {
      const value = next(draft.system.battleLook);
      if (value) draft.system.battleLook = value;
      else delete draft.system.battleLook;
    });
    rerender();
  };
  const write = (value: BattleLookSettings | undefined): void => commit(() => value);
  const patch = (value: Partial<BattleLookSettings>): void => commit((current) => patchBattleLook(current, value));

  const skin = BATTLE_SKINS[resolveSkinId(project.system.battleUiStyle)];
  if (skin?.motionStyle !== "retro") {
    const currentTheme = MONSTER_BATTLE_THEMES[look.monsterTheme];
    const row = el("div", { class: "db-battle-look-row" });
    for (const id of MONSTER_BATTLE_THEME_IDS) {
      const theme = MONSTER_BATTLE_THEMES[id];
      const active = id === look.monsterTheme;
      row.append(el("button", {
        class: `db-battle-look-card${active ? " is-active" : ""}`,
        attrs: { type: "button", "aria-pressed": String(active), title: `${theme.label} — ${theme.description}` },
        dataset: { testid: `db-battle-monster-look-${id}`, monsterTheme: id },
        on: { click: () => patch({ monsterTheme: id, font: undefined, accent: undefined }) },
        children: [
          el("img", { attrs: { src: monsterBattleLookThumbnailUrl(id), alt: "", loading: "lazy", width: "128", height: "96" } }),
          el("strong", { text: theme.label }),
        ],
      }));
    }
    const status = el("div", {
      class: "db-battle-look-status",
      dataset: { testid: "db-battle-look-status" },
      children: [
        el("span", { text: currentTheme.label }),
        ...(look.monsterCustomized
          ? [
              el("em", { class: "db-battle-look-custom", text: "사용자 설정" }),
              el("button", {
                class: "db-ws-btn",
                text: "되돌리기",
                attrs: { type: "button", title: "테마 기본값으로 되돌립니다" },
                dataset: { testid: "db-battle-look-reset" },
                on: { click: () => patch({ font: undefined, accent: undefined }) },
              }),
            ]
          : []),
      ],
    });
    const gallery = el("div", { class: "db-battle-look-gallery", dataset: { testid: "db-battle-look-gallery" }, children: [row] });
    const desc = el("p", { class: "db-battle-look-caption", text: currentTheme.description });
    const axes = el("div", {
      class: "db-battle-look-axes",
      dataset: { testid: "db-battle-look-axes" },
      children: fontAndAccentControls(saved, currentTheme.font, look.accent, patch),
    });
    const details = el("details", {
      class: "db-battle-details",
      dataset: { testid: "db-battle-look-details" },
      children: [
        el("summary", {
          class: "db-battle-details-summary",
          children: [
            el("span", { text: "글꼴 · 강조색 직접 조절" }),
            el("small", { text: look.monsterCustomized ? "사용자 설정 적용 중" : "테마 기본값" }),
          ],
        }),
        el("div", { class: "db-battle-details-body", children: [axes] }),
      ],
    }) as HTMLDetailsElement;
    details.open = lookDetailsOpen;
    details.addEventListener("toggle", () => {
      lookDetailsOpen = details.open;
    });
    return [status, gallery, desc, details];
  }

  const presetAxes = BATTLE_LOOK_PRESETS[look.preset].axes;
  if (lastPresetId !== look.preset || !selectedGroup) {
    selectedGroup = BATTLE_LOOK_PRESETS[look.preset].group;
    lastPresetId = look.preset;
  }
  const activeGroup = selectedGroup;

  const rows = new Map<LookGroup, HTMLElement>();
  const tabButtons = new Map<LookGroup, HTMLButtonElement>();

  const gallery = el("div", { class: "db-battle-look-gallery", dataset: { testid: "db-battle-look-gallery" } });
  for (const group of LOOK_GROUPS) {
    const row = el("div", { class: "db-battle-look-row", dataset: { group } });
    for (const id of BATTLE_LOOK_PRESET_IDS) {
      const preset = BATTLE_LOOK_PRESETS[id];
      if (preset.group !== group) continue;
      const active = id === look.preset;
      row.append(el("button", {
        class: `db-battle-look-card${active ? " is-active" : ""}`,
        attrs: { type: "button", "aria-pressed": String(active), title: `${preset.label} — ${preset.description}` },
        dataset: { testid: `db-battle-look-preset-${id}`, preset: id },
        on: {
          click: () => {
            selectedGroup = group;
            lastPresetId = id;
            write(battleLookForPreset(id));
          },
        },
        children: [
          el("img", { attrs: { src: battleLookThumbnailUrl(id), alt: "", loading: "lazy", width: "128", height: "96" } }),
          el("strong", { text: preset.label }),
        ],
      }));
    }
    row.hidden = group !== activeGroup;
    rows.set(group, row);
    gallery.append(row);
  }

  const switchGroup = (group: LookGroup): void => {
    selectedGroup = group;
    for (const [key, row] of rows) row.hidden = key !== group;
    for (const [key, btn] of tabButtons) {
      const on = key === group;
      btn.classList.toggle("is-active", on);
      btn.setAttribute("aria-selected", String(on));
    }
  };

  const tabBar = el("div", {
    class: "db-battle-look-tabs",
    attrs: { role: "tablist", "aria-label": "화면 분위기 분류" },
    dataset: { testid: "db-battle-look-tabs" },
  });
  for (const group of LOOK_GROUPS) {
    const on = group === activeGroup;
    const btn = el("button", {
      class: `db-battle-look-tab${on ? " is-active" : ""}`,
      text: BATTLE_LOOK_GROUP_LABELS[group],
      attrs: { type: "button", role: "tab", "aria-selected": String(on) },
      dataset: { testid: `db-battle-look-tab-${group}` },
      on: { click: () => switchGroup(group) },
    }) as HTMLButtonElement;
    tabButtons.set(group, btn);
    tabBar.append(btn);
  }

  const status = el("div", {
    class: "db-battle-look-status",
    dataset: { testid: "db-battle-look-status" },
    children: [
      el("span", { text: BATTLE_LOOK_PRESETS[look.preset].label }),
      ...(look.customized
        ? [
            el("em", { class: "db-battle-look-custom", text: "사용자 설정" }),
            el("button", {
              class: "db-ws-btn",
              text: "되돌리기",
              attrs: { type: "button", title: "프리셋 기본값으로 되돌립니다" },
              dataset: { testid: "db-battle-look-reset" },
              on: { click: () => write(battleLookForPreset(look.preset)) },
            }),
          ]
        : []),
    ],
  });

  const topBar = el("div", { class: "db-battle-look-bar", children: [tabBar, status] });
  const desc = el("p", { class: "db-battle-look-caption", text: BATTLE_LOOK_PRESETS[look.preset].description });

  const choice = <T extends string | number>(
    label: string,
    testid: string,
    ids: readonly T[],
    labels: Readonly<Record<T, string>>,
    value: T,
    presetValue: T,
    onChange: (value: T) => void,
  ): HTMLElement => {
    const select = el("select", { dataset: { testid } }) as HTMLSelectElement;
    for (const id of ids) {
      select.append(el("option", { text: id === presetValue ? `${labels[id]} · 기본` : labels[id], attrs: { value: String(id) } }));
    }
    select.value = String(value);
    select.addEventListener("change", () => {
      const next = ids.find((id) => String(id) === select.value);
      if (next !== undefined) onChange(next);
    });
    return field(label, select);
  };
  const toggle = (label: string, testid: string, key: "turnOrder" | "enemyNames" | "enemyHp"): HTMLElement => {
    const input = el("input", { attrs: { type: "checkbox" }, dataset: { testid } }) as HTMLInputElement;
    input.checked = look[key];
    input.addEventListener("change", () => patch({ [key]: input.checked } as Partial<BattleLookSettings>));
    return el("label", { class: "db-checkbox-field", children: [input, el("span", { text: label })] });
  };

  const presetFont = presetAxes.font ?? BATTLE_LOOK_WINDOW_FONTS[look.window];
  const axes = el("div", {
    class: "db-battle-look-axes",
    dataset: { testid: "db-battle-look-axes" },
    children: [
      choice("파티 상태", "db-battle-look-party", BATTLE_LOOK_PARTY_IDS, BATTLE_LOOK_PARTY_LABELS, look.party, presetAxes.party, (value) => patch({ party: value })),
      choice("명령 배치", "db-battle-look-command", BATTLE_LOOK_COMMAND_IDS, BATTLE_LOOK_COMMAND_LABELS, look.command, presetAxes.command, (value) => patch({ command: value })),
      choice("전장 크기", "db-battle-look-field", BATTLE_LOOK_FIELD_IDS, BATTLE_LOOK_FIELD_LABELS, look.field, presetAxes.field, (value) => patch({ field: value })),
      choice("창 스타일", "db-battle-look-window", BATTLE_LOOK_WINDOW_IDS, BATTLE_LOOK_WINDOW_LABELS, look.window, presetAxes.window, (value) => patch({ window: value })),
      ...fontAndAccentControls(saved, presetFont, look.accent, patch),
    ],
  });
  const toggles = el("div", {
    class: "db-battle-look-toggles",
    children: [
      toggle("차례 순서 줄", "db-battle-look-turn-order", "turnOrder"),
      toggle("적 이름표", "db-battle-look-enemy-names", "enemyNames"),
      toggle("적 체력 막대", "db-battle-look-enemy-hp", "enemyHp"),
    ],
  });

  const details = el("details", {
    class: "db-battle-details",
    dataset: { testid: "db-battle-look-details" },
    children: [
      el("summary", {
        class: "db-battle-details-summary",
        children: [
          el("span", { text: "배치 · 창 · 색 직접 조절" }),
          el("small", { text: look.customized ? "사용자 설정 적용 중" : "프리셋 기본값" }),
        ],
      }),
      el("div", { class: "db-battle-details-body", children: [axes, toggles] }),
    ],
  }) as HTMLDetailsElement;
  details.open = lookDetailsOpen;
  details.addEventListener("toggle", () => {
    lookDetailsOpen = details.open;
  });

  return [topBar, gallery, desc, details];
}

export async function openLookBattleTest(initialTroopId: string | undefined): Promise<void> {
  const modal = await import("@/editor/panels/testPlayModal");
  if (initialTroopId) await modal.openTroopBattleTestModal(initialTroopId);
  else await modal.openRandomTroopBattleTestModal();
}
