// editor/panels/databaseFieldBossForm.ts
// 자료집 › 적 탭의 「현장 커맨드 거대보스」 편집 폼 + 실시간 타일 점유·약점 부위 미리보기 캔버스.

import { numberField, selectLiteral, textField } from "./databaseControls";
import { updateDatabaseRecord } from "@/editor/databaseActions";
import {
  FIELD_BOSS_BREAK_EFFECTS,
  FIELD_SKILL_ELEMENTS,
  defaultFieldBossParts,
  normalizeEnemyFieldBossProfile,
} from "@/project/fieldCommandCombat";
import { store } from "@/project/store";
import type {
  EnemyFieldBossPart,
  EnemyFieldBossProfile,
  EnemyRecord,
  FieldBossBreakEffect,
  FieldSkillElement,
} from "@/project/types";
import { el } from "@/util/dom";

const currentEnemy = (record: EnemyRecord): EnemyRecord =>
  store.getCurrent().database.enemies.find((e) => e.id === record.id) ?? record;

const ELEMENT_LABELS: Readonly<Record<FieldSkillElement, string>> = {
  physical: "⚔ 물리",
  fire: "🔥 화염",
  ice: "❄ 빙결",
  lightning: "⚡ 번개",
  arcane: "✦ 비전",
};

const BREAK_LABELS: Readonly<Record<FieldBossBreakEffect, string>> = {
  atkDown: "공격력 약화",
  breathNarrow: "브레스 폭 축소",
  groggyShock: "즉시 경직·그로기",
  stopRepair: "수리·회복 기관 정지 (전차형)",
  shatterShield: "본체 외장 실드 해제 (방어붕괴)",
};

function drawBossFootprintPreview(canvas: HTMLCanvasElement, profile: EnemyFieldBossProfile): void {
  const cols = 13;
  const rows = 11;
  const cell = 18;
  canvas.width = cols * cell;
  canvas.height = rows * cell;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;

  ctx.fillStyle = "#141826";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  ctx.strokeStyle = "#262d45";
  ctx.lineWidth = 1;
  for (let x = 0; x <= cols; x += 1) {
    ctx.beginPath();
    ctx.moveTo(x * cell, 0);
    ctx.lineTo(x * cell, canvas.height);
    ctx.stroke();
  }
  for (let y = 0; y <= rows; y += 1) {
    ctx.beginPath();
    ctx.moveTo(0, y * cell);
    ctx.lineTo(canvas.width, y * cell);
    ctx.stroke();
  }

  const anchorX = 6;
  const anchorY = 9;
  const w = Math.min(11, Math.max(1, profile.widthTiles));
  const h = Math.min(9, Math.max(1, profile.heightTiles));
  const left = anchorX - Math.floor((w - 1) / 2);
  const top = anchorY - h + 1;

  ctx.fillStyle = "rgba(239, 68, 68, 0.25)";
  ctx.strokeStyle = "rgba(251, 146, 60, 0.85)";
  ctx.lineWidth = 1.6;
  ctx.fillRect(left * cell + 1, top * cell + 1, w * cell - 2, h * cell - 2);
  ctx.strokeRect(left * cell + 1, top * cell + 1, w * cell - 2, h * cell - 2);

  const parts = profile.parts ?? defaultFieldBossParts(profile.widthTiles, profile.heightTiles);
  for (const pt of parts) {
    const px = (anchorX + pt.offsetX + 0.5) * cell;
    const py = (anchorY + pt.offsetY + 0.5) * cell;
    ctx.save();
    ctx.translate(px, py);
    ctx.rotate(Math.PI / 4);
    ctx.fillStyle = pt.isCore ? "rgba(250, 204, 21, 0.45)" : "rgba(56, 189, 248, 0.38)";
    ctx.strokeStyle = pt.isCore ? "#fde047" : "#7dd3fc";
    ctx.lineWidth = 1.5;
    ctx.fillRect(-5, -5, 10, 10);
    ctx.strokeRect(-5, -5, 10, 10);
    ctx.restore();
  }
}

export function fieldBossFields(record: EnemyRecord, rerender: () => void): HTMLElement[] {
  const live = currentEnemy(record);
  const explicit = live.fieldBoss;
  const mode = explicit ? "custom" : "auto";

  const modeField = selectLiteral(
    "거대보스 규격",
    "db-field-enemy-field-boss-mode",
    mode,
    ["auto", "custom"],
    (val) => {
      if (val === "auto") {
        updateDatabaseRecord("enemies", record.id, { fieldBoss: undefined });
      } else {
        updateDatabaseRecord("enemies", record.id, {
          fieldBoss: {
            widthTiles: 3,
            heightTiles: 9,
            chargeTitle: "대지 분쇄 강타",
            chargeKind: "slam",
            chargeLocks: ["physical", "ice", "lightning"],
            magmaCrystals: 2,
            parts: defaultFieldBossParts(3, 9),
          },
        });
      }
      rerender();
    },
  );

  if (!explicit) {
    return [
      el("p", {
        class: "db-ws-usage",
        text: "자동 모드에서는 맵 이벤트 footprint 크기(3×3 · 3×9 · 10×10)에 맞춰 기본 부위와 차징 락이 자동 배치됩니다.",
      }),
      modeField,
    ];
  }

  const normalized = normalizeEnemyFieldBossProfile(explicit)!;
  const canvas = document.createElement("canvas");
  Object.assign(canvas.style, {
    width: "234px",
    height: "198px",
    borderRadius: "6px",
    border: "1px solid var(--border-subtle)",
    imageRendering: "pixelated",
  });
  drawBossFootprintPreview(canvas, normalized);

  const patchBoss = (mutate: (draft: EnemyFieldBossProfile) => void, shouldRerender = false): void => {
    const cur = normalizeEnemyFieldBossProfile(currentEnemy(record).fieldBoss) ?? { widthTiles: 3, heightTiles: 9 };
    const draft = structuredClone(cur);
    mutate(draft);
    const saved = normalizeEnemyFieldBossProfile(draft);
    updateDatabaseRecord("enemies", record.id, { fieldBoss: saved });
    if (saved) drawBossFootprintPreview(canvas, saved);
    if (shouldRerender) rerender();
  };

  const presetRow = el("div", {
    attrs: { style: "display:flex;gap:6px;flex-wrap:wrap;margin:4px 0;" },
  });
  for (const [lbl, w, h, title, kind] of [
    ["3×3 군주 프리셋", 3, 3, "암흑 파동 응축", "slam"],
    ["3×9 거신 프리셋", 3, 9, "대지 분쇄 강타", "slam"],
    ["10×10 고룡 프리셋", 10, 10, "심연 용암 브레스", "cone"],
  ] as const) {
    const btn = el("button", {
      class: "btn btn-sm",
      text: lbl,
      attrs: { type: "button" },
    });
    btn.addEventListener("click", () => {
      patchBoss((draft) => {
        draft.widthTiles = w;
        draft.heightTiles = h;
        draft.chargeTitle = title;
        draft.chargeKind = kind;
        draft.chargeLocks = w >= 8 ? ["physical", "ice", "lightning", "arcane"] : ["physical", "ice", "lightning"];
        draft.magmaCrystals = 2;
        delete draft.counterBreakerElement;
        draft.parts = defaultFieldBossParts(w, h);
      }, true);
    });
    presetRow.append(btn);
  }
  const dtBtn = el("button", {
    class: "btn btn-sm",
    text: "드래곤 전차·반격 퍼즐",
    attrs: { type: "button" },
    dataset: { testid: "db-field-enemy-boss-preset-dragon-tank" },
  });
  dtBtn.addEventListener("click", () => {
    patchBoss((draft) => {
      draft.widthTiles = 3;
      draft.heightTiles = 9;
      draft.chargeTitle = "마도 증기 포격";
      draft.chargeKind = "slam";
      draft.chargeLocks = ["lightning", "ice", "arcane"];
      draft.counterBreakerElement = "lightning";
      draft.magmaCrystals = 2;
      draft.parts = [
        { partId: "repair_head", label: "수리 두부", offsetX: 0, offsetY: -4.2, hpPercent: 12, breakEffect: "stopRepair" },
        { partId: "armor_wheel", label: "외장 실드갑", offsetX: -1.3, offsetY: -2.3, hpPercent: 14, breakEffect: "shatterShield" },
        { partId: "core_engine", label: "동력 코어", offsetX: 1.2, offsetY: -1.2, isCore: true, breakEffect: "groggyShock" },
      ];
    }, true);
  });
  presetRow.append(dtBtn);

  const chargeTitleRow = textField(
    "필살 차징명",
    "db-field-enemy-boss-charge-title",
    normalized.chargeTitle ?? "",
    (val) => {
      patchBoss((d) => {
        d.chargeTitle = val.trim() || undefined;
      });
    },
  );

  const lockWrap = el("div", {
    attrs: { style: "display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-top:4px;" },
    dataset: { testid: "db-field-enemy-boss-locks" },
  });
  lockWrap.append(el("span", { text: "차징 속성 락:", attrs: { style: "font-size:12px;font-weight:600;" } }));
  const activeLocks = new Set(normalized.chargeLocks ?? ["physical", "ice", "lightning"]);
  for (const elem of FIELD_SKILL_ELEMENTS) {
    const chk = el("input", { attrs: { type: "checkbox" } }) as HTMLInputElement;
    chk.checked = activeLocks.has(elem);
    chk.addEventListener("change", () => {
      patchBoss((d) => {
        const set = new Set(d.chargeLocks ?? []);
        if (chk.checked) set.add(elem);
        else set.delete(elem);
        d.chargeLocks = [...set].slice(0, 4);
      }, true);
    });
    const chip = el("label", {
      attrs: { style: "display:inline-flex;align-items:center;gap:4px;font-size:12px;cursor:pointer;" },
      children: [chk, el("span", { text: ELEMENT_LABELS[elem] })],
    });
    lockWrap.append(chip);
  }

  const partsList = el("div", {
    attrs: { style: "display:flex;flex-direction:column;gap:4px;margin-top:6px;" },
    dataset: { testid: "db-field-enemy-boss-parts" },
  });
  const currentParts: EnemyFieldBossPart[] = normalized.parts ?? defaultFieldBossParts(normalized.widthTiles, normalized.heightTiles);
  currentParts.forEach((pt, pIdx) => {
    const row = el("div", {
      attrs: { style: "display:grid;grid-template-columns:minmax(72px,1.1fr) 48px 48px minmax(96px,1.2fr) auto;gap:4px;align-items:center;" },
    });
    const lblIn = el("input", { attrs: { type: "text", title: "부위 이름" } }) as HTMLInputElement;
    lblIn.value = pt.label;
    lblIn.addEventListener("change", () => {
      patchBoss((d) => {
        const arr = [...(d.parts ?? currentParts)];
        if (arr[pIdx]) arr[pIdx] = { ...arr[pIdx]!, label: lblIn.value.trim() || pt.label };
        d.parts = arr;
      });
    });
    const oxIn = el("input", { attrs: { type: "number", step: "0.5", title: "X 오프셋" } }) as HTMLInputElement;
    oxIn.value = String(pt.offsetX);
    oxIn.addEventListener("change", () => {
      patchBoss((d) => {
        const arr = [...(d.parts ?? currentParts)];
        if (arr[pIdx]) arr[pIdx] = { ...arr[pIdx]!, offsetX: Number(oxIn.value) || 0 };
        d.parts = arr;
      });
    });
    const oyIn = el("input", { attrs: { type: "number", step: "0.5", title: "Y 오프셋" } }) as HTMLInputElement;
    oyIn.value = String(pt.offsetY);
    oyIn.addEventListener("change", () => {
      patchBoss((d) => {
        const arr = [...(d.parts ?? currentParts)];
        if (arr[pIdx]) arr[pIdx] = { ...arr[pIdx]!, offsetY: Number(oyIn.value) || 0 };
        d.parts = arr;
      });
    });
    const brkSel = el("select", {}) as HTMLSelectElement;
    for (const bk of FIELD_BOSS_BREAK_EFFECTS) {
      const opt = el("option", { text: BREAK_LABELS[bk], attrs: { value: bk } }) as HTMLOptionElement;
      brkSel.append(opt);
    }
    brkSel.value = pt.breakEffect;
    brkSel.addEventListener("change", () => {
      patchBoss((d) => {
        const arr = [...(d.parts ?? currentParts)];
        if (arr[pIdx]) arr[pIdx] = { ...arr[pIdx]!, breakEffect: brkSel.value as FieldBossBreakEffect };
        d.parts = arr;
      });
    });
    const delBtn = el("button", { class: "btn btn-sm", text: "×", attrs: { type: "button", title: "부위 삭제" } });
    delBtn.addEventListener("click", () => {
      patchBoss((d) => {
        const arr = [...(d.parts ?? currentParts)];
        arr.splice(pIdx, 1);
        d.parts = arr;
      }, true);
    });
    row.append(lblIn, oxIn, oyIn, brkSel, delBtn);
    partsList.append(row);
  });

  const addPartBtn = el("button", {
    class: "btn btn-sm",
    text: "+ 부위 추가",
    attrs: { type: "button" },
    dataset: { testid: "db-field-enemy-boss-add-part" },
  });
  addPartBtn.addEventListener("click", () => {
    patchBoss((d) => {
      const arr = [...(d.parts ?? currentParts)];
      if (arr.length >= 5) return;
      arr.push({
        partId: `part_${arr.length + 1}`,
        label: `부위 ${arr.length + 1}`,
        offsetX: 0,
        offsetY: -2,
        hpPercent: 22,
        breakEffect: "atkDown",
      });
      d.parts = arr;
    }, true);
  });

  const grid = el("div", {
    class: "db-enemy-stat-grid",
    children: [
      modeField,
      numberField("가로 폭(타일)", "db-field-enemy-boss-w", normalized.widthTiles, (v) => patchBoss((d) => { d.widthTiles = v; }), { min: 1, max: 12, step: 1 }),
      numberField("세로 높이(타일)", "db-field-enemy-boss-h", normalized.heightTiles, (v) => patchBoss((d) => { d.heightTiles = v; }), { min: 1, max: 12, step: 1 }),
      selectLiteral(
        "차징 범위 도형",
        "db-field-enemy-boss-charge-kind",
        normalized.chargeKind ?? "slam",
        ["slam", "cone"],
        (v) => patchBoss((d) => { d.chargeKind = v; }),
      ),
      numberField("폭뢰석 수", "db-field-enemy-boss-crystals", normalized.magmaCrystals ?? 2, (v) => patchBoss((d) => { d.magmaCrystals = v; }), { min: 0, max: 4, step: 1 }),
      selectLiteral(
        "반격 파훼 속성",
        "db-field-enemy-boss-counter-elem",
        normalized.counterBreakerElement ?? "none",
        ["none", ...FIELD_SKILL_ELEMENTS],
        (v) => patchBoss((d) => {
          if (v === "none") delete d.counterBreakerElement;
          else d.counterBreakerElement = v;
        }),
      ),
      chargeTitleRow,
    ],
  });

  return [presetRow, canvas, grid, lockWrap, partsList, addPartBtn];
}
