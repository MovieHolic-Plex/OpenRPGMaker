// project/plugins/starterTemplates.ts — Built-in showcase starter plugins (Phase 1–4 reference templates).
// Users can attach these in 1 click from the Plugin Manager or inspect them as authoring examples.

export interface PluginStarterTemplate {
  readonly id: string;
  readonly title: string;
  readonly category: "field" | "battle" | "meta" | "editor";
  readonly summary: string;
  readonly phases: string;
  readonly source: string;
}

export const PLUGIN_STARTER_TEMPLATES: readonly PluginStarterTemplate[] = [
  {
    id: "stamina-dash",
    title: "대시 & 스태미나 게이지",
    category: "field",
    summary: "달릴 때 스태미나 소모, 탈진 시 이동 감속, 상단 게이지 HUD와 회복 명령 제공.",
    phases: "Phase 1+2",
    source: `export default definePlugin({
  id: "stamina-dash",
  name: "대시 & 스태미나 게이지",
  version: "1.0.0",
  author: "OPRN Starter",
  description: "달릴 때 스태미나를 소모하고 탈진 시 이동 속도를 줄이며 HUD 게이지를 표시합니다.",
  permissions: ["runtime:state", "runtime:hud"],
  params: {
    maxStamina: { type: "number", label: "최대 스태미나", default: 100, min: 20, max: 500 },
    drainPerStep: { type: "number", label: "달리기 소모량", default: 6, min: 1, max: 50 },
    regenPerTick: { type: "number", label: "회복 속도(틱당)", default: 2, min: 1, max: 20 },
    disableSwitch: { type: "switch", label: "실내 금지 스위치" },
    hudSlot: {
      type: "select",
      label: "HUD 위치",
      default: "hud.topLeft",
      options: [
        { value: "hud.topLeft", label: "왼쪽 위" },
        { value: "hud.topRight", label: "오른쪽 위" },
        { value: "hud.bottomLeft", label: "왼쪽 아래" },
      ],
    },
  },
  commands: {
    refill: {
      label: "스태미나 회복",
      description: "현재 스태미나를 지정량만큼 회복합니다.",
      args: {
        amount: { type: "number", label: "회복량", default: 50, min: 1, max: 500 },
      },
      run(ctx, args) {
        const max = Number(ctx.params.maxStamina ?? 100);
        const cur = Number(ctx.state.get("cur") ?? max);
        const add = Number(args.amount ?? 50);
        ctx.state.set("cur", Math.min(max, cur + add));
        ctx.state.set("exhausted", false);
      },
    },
  },
  hooks: {
    onNewGame(ctx) {
      ctx.state.set("cur", Number(ctx.params.maxStamina ?? 100));
      ctx.state.set("exhausted", false);
    },
    onStep(ctx, payload) {
      const lockSw = String(ctx.params.disableSwitch ?? "");
      if (lockSw && ctx.game.getSwitch(lockSw)) return;
      const max = Number(ctx.params.maxStamina ?? 100);
      const cur = Number(ctx.state.get("cur") ?? max);
      if (payload.running) {
        const next = Math.max(0, cur - Number(ctx.params.drainPerStep ?? 6));
        ctx.state.set("cur", next);
        if (next === 0) ctx.state.set("exhausted", true);
      }
    },
    onTick(ctx) {
      const max = Number(ctx.params.maxStamina ?? 100);
      const cur = Number(ctx.state.get("cur") ?? max);
      if (cur < max) {
        const next = Math.min(max, cur + Number(ctx.params.regenPerTick ?? 2));
        ctx.state.set("cur", next);
        if (next >= max * 0.3) ctx.state.set("exhausted", false);
      }
    },
    onMoveSpeed(ctx, payload) {
      if (ctx.state.get("exhausted") === true) return payload.speed * 0.65;
      return payload.speed;
    },
    onHud(ctx) {
      const lockSw = String(ctx.params.disableSwitch ?? "");
      if (lockSw && ctx.game.getSwitch(lockSw)) return null;
      const max = Number(ctx.params.maxStamina ?? 100);
      const cur = Number(ctx.state.get("cur") ?? max);
      const exhausted = ctx.state.get("exhausted") === true;
      const slot = String(ctx.params.hudSlot ?? "hud.topLeft") as "hud.topLeft" | "hud.topRight" | "hud.bottomLeft";
      return {
        slot,
        scene: "field",
        node: {
          kind: "panel",
          children: [
            {
              kind: "bar",
              label: exhausted ? "탈진!" : "스태미나",
              value: cur,
              max,
              tone: exhausted ? "danger" : cur < max * 0.3 ? "warning" : "success",
            },
          ],
        },
      };
    },
  },
});
`,
  },
  {
    id: "roguelike-relics",
    title: "로그라이크 유물 · 패시브",
    category: "battle",
    summary: "유물 획득 명령, 전투 첫 턴 피해 강화, 상점 할인, 상단 유물 배지 HUD + DB 유물 표 탭.",
    phases: "Phase 1+2+4",
    source: `export default definePlugin({
  id: "roguelike-relics",
  name: "로그라이크 유물 · 패시브",
  version: "1.0.0",
  author: "OPRN Starter",
  description: "보유 유물에 따라 전투 피해 보정·상점 할인을 적용하고 상단에 유물 배지를 표시합니다.",
  permissions: ["runtime:state", "runtime:battle", "runtime:hud", "runtime:menu", "editor:read", "editor:writeDb"],
  params: {
    firstTurnBonusPct: { type: "number", label: "광전사 유물 첫턴 피해(%)", default: 30, min: 5, max: 200 },
    merchantDiscountPct: { type: "number", label: "상인 인장 할인(%)", default: 20, min: 5, max: 70 },
  },
  commands: {
    grantRelic: {
      label: "유물 획득",
      args: {
        relicId: {
          type: "select",
          label: "유물",
          default: "berserk_fang",
          options: [
            { value: "berserk_fang", label: "광전사의 송곳니 (첫턴 피해+)" },
            { value: "merchant_seal", label: "상인의 인장 (상점 할인)" },
            { value: "iron_charm", label: "철벽의 부적 (받는 피해 -15%)" },
          ],
        },
      },
      run(ctx, args) {
        const id = String(args.relicId ?? "berserk_fang");
        const held = (ctx.state.get("relics") as string[] | undefined) ?? [];
        if (!held.includes(id)) ctx.state.set("relics", [...held, id]);
      },
    },
  },
  hooks: {
    onBattleStart(ctx) {
      ctx.state.set("battleTurn", 0);
    },
    onTurnStart(ctx, payload) {
      ctx.state.set("battleTurn", payload.turn);
    },
    onModifyDamage(ctx, payload) {
      const held = (ctx.state.get("relics") as string[] | undefined) ?? [];
      let dmg = payload.damage;
      const turn = Number(ctx.state.get("battleTurn") ?? 1);
      if (payload.attackerSide === "actor" && turn <= 1 && held.includes("berserk_fang")) {
        dmg = Math.round(dmg * (1 + Number(ctx.params.firstTurnBonusPct ?? 30) / 100));
      }
      if (payload.targetSide === "actor" && held.includes("iron_charm")) {
        dmg = Math.round(dmg * 0.85);
      }
      return dmg;
    },
    onShopPrice(ctx, payload) {
      const held = (ctx.state.get("relics") as string[] | undefined) ?? [];
      if (payload.mode === "buy" && held.includes("merchant_seal")) {
        return Math.max(1, Math.round(payload.price * (1 - Number(ctx.params.merchantDiscountPct ?? 20) / 100)));
      }
      return payload.price;
    },
    onHud(ctx) {
      const held = (ctx.state.get("relics") as string[] | undefined) ?? [];
      if (held.length === 0) return null;
      const labels: Record<string, string> = {
        berserk_fang: "송곳니",
        merchant_seal: "상인 인장",
        iron_charm: "철벽 부적",
      };
      return {
        slot: "hud.topRight",
        node: {
          kind: "row",
          gap: 4,
          wrap: true,
          children: held.map((id) => ({ kind: "badge" as const, label: labels[id] ?? id, tone: "primary" as const })),
        },
      };
    },
  },
  menuTabs: [
    {
      id: "relics",
      label: "보유 유물",
      render(ctx) {
        const held = (ctx.state.get("relics") as string[] | undefined) ?? [];
        return {
          kind: "panel",
          title: "보유 유물 목록",
          children: held.length === 0
            ? [{ kind: "text", value: "아직 획득한 유물이 없습니다.", tone: "muted" }]
            : [{
                kind: "list",
                items: held.map((id) => ({ id, label: id, badge: "장착중" })),
              }],
        };
      },
    },
  ],
  editor: {
    tabs: [
      {
        id: "relic-catalog",
        label: "유물 테이블",
        description: "유물 밸런스 수치를 확인하고 프로젝트 pluginData에 메모합니다.",
        render(ctx) {
          const data = ctx.getPluginData();
          const note = typeof data.balanceNote === "string" ? data.balanceNote : "기본 밸런스";
          return {
            kind: "col",
            gap: 8,
            children: [
              { kind: "text", value: "현재 유물 효과 요약", bold: true },
              {
                kind: "table",
                columns: ["유물 ID", "효과", "설정값"],
                rows: [
                  ["berserk_fang", "전투 첫 턴 피해 증가", "+" + String(ctx.params.firstTurnBonusPct ?? 30) + "%"],
                  ["merchant_seal", "상점 구매가 할인", "-" + String(ctx.params.merchantDiscountPct ?? 20) + "%"],
                  ["iron_charm", "아군 받는 피해 감소", "-15%"],
                ],
              },
              { kind: "badge", label: "메모: " + note, tone: "info" },
              { kind: "button", label: "밸런스 메모 기록", actionId: "stampNote", tone: "primary" },
            ],
          };
        },
        onAction(ctx, actionId) {
          if (actionId === "stampNote") {
            ctx.setPluginData({ ...ctx.getPluginData(), balanceNote: "검수 완료" });
          }
        },
      },
    ],
  },
});
`,
  },
  {
    id: "new-game-plus",
    title: "뉴게임+ 회차 계승",
    category: "meta",
    summary: "엔딩 클리어 횟수와 골드 보너스를 세이브 바깥 globalMeta에 저장해 다음 회차에 자동 계승.",
    phases: "Phase 1+2",
    source: `export default definePlugin({
  id: "new-game-plus",
  name: "뉴게임+ 회차 계승",
  version: "1.0.0",
  author: "OPRN Starter",
  description: "엔딩 클리어 기록을 전역 메타에 저장해 새 게임 시작 시 회차 보너스 골드와 스위치를 부여합니다.",
  permissions: ["runtime:state", "runtime:globalMeta", "runtime:hud"],
  params: {
    bonusGoldPerClear: { type: "number", label: "클리어당 보너스 골드", default: 500, min: 0, max: 99999 },
    ngPlusSwitch: { type: "switch", label: "뉴게임+ 활성 스위치" },
  },
  hooks: {
    onEnding(ctx, payload) {
      const clears = Number(ctx.globalMeta.get("clears") ?? 0) + 1;
      const endings = (ctx.globalMeta.get("endings") as string[] | undefined) ?? [];
      ctx.globalMeta.set("clears", clears);
      if (!endings.includes(payload.endingId)) {
        ctx.globalMeta.set("endings", [...endings, payload.endingId]);
      }
    },
    onNewGame(ctx) {
      const clears = Number(ctx.globalMeta.get("clears") ?? 0);
      if (clears <= 0) return;
      ctx.state.set("cycle", clears + 1);
      const bonus = clears * Number(ctx.params.bonusGoldPerClear ?? 500);
      if (bonus > 0) ctx.game.addGold(bonus);
      const sw = String(ctx.params.ngPlusSwitch ?? "");
      if (sw) ctx.game.setSwitch(sw, true);
    },
    onHud(ctx) {
      const cycle = Number(ctx.state.get("cycle") ?? 1);
      if (cycle <= 1) return null;
      return {
        slot: "hud.bottomRight",
        node: { kind: "badge", label: "NG+ " + String(cycle) + "회차", tone: "info" },
      };
    },
  },
});
`,
  },
  {
    id: "dialogue-csv-sync",
    title: "대사·번역 CSV 내보내기/검사",
    category: "editor",
    summary: "Phase 4 에디터 액션·탭·린트·AI 도구 모범 예제: 모든 대사를 CSV로 추출하고 빈 대사를 린트로 탐지.",
    phases: "Phase 4",
    source: `export default definePlugin({
  id: "dialogue-csv-sync",
  name: "대사·번역 CSV 동기화",
  version: "1.0.0",
  author: "OPRN Starter",
  description: "프로젝트의 모든 이벤트 대사를 CSV로 내보내거나 가져오고 빈 대사 경고를 린트에 보고합니다.",
  permissions: ["editor:read", "editor:writeEvents", "editor:lint", "editor:filePicker", "editor:aiTools"],
  editor: {
    actions: {
      exportCsv: {
        label: "대사 CSV 내보내기",
        description: "전체 맵 이벤트 대사를 UTF-8 CSV 파일로 저장합니다.",
        run(ctx) {
          const rows = ctx.listDialogueLines();
          const esc = (s: string) => '"' + s.replace(/"/g, '""') + '"';
          const lines = ["mapId,eventId,pageIndex,commandIndex,speaker,body"];
          for (const r of rows) {
            lines.push([r.mapId, r.eventId, String(r.pageIndex), String(r.commandIndex), esc(r.speaker ?? ""), esc(r.body)].join(","));
          }
          ctx.saveTextFile("dialogue-export.csv", lines.join("\\n"), "text/csv;charset=utf-8");
          return { summary: "대사 " + String(rows.length) + "줄을 CSV로 내보냈습니다." };
        },
      },
    },
    tabs: [
      {
        id: "dialogue-overview",
        label: "대사 현황",
        render(ctx) {
          const rows = ctx.listDialogueLines();
          const sample = rows.slice(0, 20).map((r) => [r.mapId, r.speaker ?? "-", r.body.slice(0, 48)]);
          return {
            kind: "col",
            gap: 8,
            children: [
              { kind: "badge", label: "총 대사 " + String(rows.length) + "줄", tone: "info" },
              { kind: "table", columns: ["맵", "화자", "대사 미리보기"], rows: sample },
            ],
          };
        },
      },
    ],
    lint(ctx) {
      const issues: { code: string; severity: "warning"; message: string; targetId?: string }[] = [];
      for (const line of ctx.listDialogueLines()) {
        if (!line.body.trim()) {
          issues.push({
            code: "empty-dialogue",
            severity: "warning",
            message: "빈 대사 명령이 있습니다 (" + line.mapId + "/" + line.eventId + ").",
            targetId: line.eventId,
          });
        }
      }
      return issues;
    },
    aiTools: [
      {
        name: "count_dialogue_lines",
        description: "Count total dialogue lines across all maps.",
        mode: "read",
        run(ctx) {
          const rows = ctx.listDialogueLines();
          return { totalLines: rows.length };
        },
      },
    ],
  },
});
`,
  },
  {
    id: "survival-hunger-torch",
    title: "생존 허기 & 횃불 연료",
    category: "field",
    summary: "걸을수록 포만감과 횃불이 소모되고, 횃불이 꺼지거나 허기지면 경고 HUD·이동 감속이 작동.",
    phases: "Phase 1+2",
    source: `export default definePlugin({
  id: "survival-hunger-torch",
  name: "생존 허기 & 횃불",
  version: "1.0.0",
  author: "OPRN Starter",
  description: "던전·야외 탐험 중 포만감과 횃불 연료를 관리하고 상단 우측 생존 게이지를 표시합니다.",
  permissions: ["runtime:state", "runtime:hud"],
  params: {
    maxHunger: { type: "number", label: "최대 포만감", default: 100, min: 20, max: 300 },
    maxTorch: { type: "number", label: "최대 횃불", default: 100, min: 20, max: 300 },
    hungerPerStep: { type: "number", label: "걸음당 허기 소모", default: 2, min: 1, max: 20 },
    torchPerStep: { type: "number", label: "걸음당 횃불 소모", default: 3, min: 1, max: 25 },
  },
  commands: {
    eatFood: {
      label: "식량 섭취",
      description: "포만감을 회복합니다.",
      args: { amount: { type: "number", label: "회복량", default: 40, min: 1, max: 300 } },
      run(ctx, args) {
        const max = Number(ctx.params.maxHunger ?? 100);
        const cur = Number(ctx.state.get("hunger") ?? max);
        ctx.state.set("hunger", Math.min(max, cur + Number(args.amount ?? 40)));
      },
    },
    relightTorch: {
      label: "횃불 점화",
      description: "횃불 연료를 가득 채웁니다.",
      args: { amount: { type: "number", label: "충전량", default: 100, min: 1, max: 300 } },
      run(ctx, args) {
        const max = Number(ctx.params.maxTorch ?? 100);
        const cur = Number(ctx.state.get("torch") ?? max);
        ctx.state.set("torch", Math.min(max, cur + Number(args.amount ?? 100)));
      },
    },
  },
  hooks: {
    onNewGame(ctx) {
      ctx.state.set("hunger", Number(ctx.params.maxHunger ?? 100));
      ctx.state.set("torch", Number(ctx.params.maxTorch ?? 100));
    },
    onStep(ctx) {
      const maxH = Number(ctx.params.maxHunger ?? 100);
      const maxT = Number(ctx.params.maxTorch ?? 100);
      const h = Number(ctx.state.get("hunger") ?? maxH);
      const t = Number(ctx.state.get("torch") ?? maxT);
      ctx.state.set("hunger", Math.max(0, h - Number(ctx.params.hungerPerStep ?? 2)));
      ctx.state.set("torch", Math.max(0, t - Number(ctx.params.torchPerStep ?? 3)));
    },
    onMoveSpeed(ctx, payload) {
      const h = Number(ctx.state.get("hunger") ?? Number(ctx.params.maxHunger ?? 100));
      return h <= 15 ? payload.speed * 0.78 : payload.speed;
    },
    onHud(ctx) {
      const maxH = Number(ctx.params.maxHunger ?? 100);
      const maxT = Number(ctx.params.maxTorch ?? 100);
      const h = Number(ctx.state.get("hunger") ?? maxH);
      const t = Number(ctx.state.get("torch") ?? maxT);
      return {
        slot: "hud.topRight",
        scene: "field",
        node: {
          kind: "panel",
          title: "생존 상태",
          children: [
            { kind: "bar", label: "포만감", value: h, max: maxH, tone: h <= 20 ? "danger" : "success", showNumbers: true },
            { kind: "bar", label: "횃불", value: t, max: maxT, tone: t <= 20 ? "warning" : "primary", showNumbers: true },
            ...(t <= 20 ? [{ kind: "badge" as const, label: "어둠 경고 · 횃불 부족", tone: "danger" as const }] : []),
          ],
        },
      };
    },
  },
});
`,
  },
  {
    id: "speedrun-timer",
    title: "스피드런 타이머 & 스플릿",
    category: "meta",
    summary: "실시간 경과 시간·걸음 수 HUD, 이벤트 스플릿 기록, ESC 메뉴 기록표 및 최고 기록(globalMeta) 저장.",
    phases: "Phase 1+2",
    source: `export default definePlugin({
  id: "speedrun-timer",
  name: "스피드런 타이머",
  version: "1.0.0",
  author: "OPRN Starter",
  description: "경과 시간과 걸음 수, 구간 스플릿을 추적하고 최고 기록을 세이브 바깥에 저장합니다.",
  permissions: ["runtime:state", "runtime:globalMeta", "runtime:hud", "runtime:menu"],
  params: {
    showSteps: { type: "boolean", label: "걸음 수 표시", default: true },
    targetSeconds: { type: "number", label: "목표 시간(초)", default: 300, min: 10, max: 36000 },
  },
  commands: {
    recordSplit: {
      label: "스플릿 기록",
      description: "현재 경과 시간을 이름으로 스플릿에 기록합니다.",
      args: {
        name: { type: "string", label: "구간 이름", default: "마을 출발" },
      },
      run(ctx, args) {
        const ms = Number(ctx.state.get("elapsedMs") ?? 0);
        const splits = (ctx.state.get("splits") as { name: string; ms: number }[] | undefined) ?? [];
        const label = String(args.name ?? "구간 " + String(splits.length + 1));
        ctx.state.set("splits", [...splits.slice(-19), { name: label, ms }]);
      },
    },
  },
  hooks: {
    onNewGame(ctx) {
      ctx.state.set("elapsedMs", 0);
      ctx.state.set("steps", 0);
      ctx.state.set("splits", []);
    },
    onStep(ctx) {
      ctx.state.set("steps", Number(ctx.state.get("steps") ?? 0) + 1);
    },
    onTick(ctx, payload) {
      ctx.state.set("elapsedMs", Number(ctx.state.get("elapsedMs") ?? 0) + payload.deltaMs);
    },
    onEnding(ctx) {
      const ms = Number(ctx.state.get("elapsedMs") ?? 0);
      const best = Number(ctx.globalMeta.get("bestMs") ?? 0);
      if (best === 0 || (ms > 0 && ms < best)) {
        ctx.globalMeta.set("bestMs", ms);
      }
    },
    onHud(ctx) {
      const ms = Number(ctx.state.get("elapsedMs") ?? 0);
      const sec = Math.floor(ms / 1000);
      const min = Math.floor(sec / 60);
      const rem = sec % 60;
      const tenths = Math.floor((ms % 1000) / 100);
      const clock = String(min).padStart(2, "0") + ":" + String(rem).padStart(2, "0") + "." + String(tenths);
      const steps = Number(ctx.state.get("steps") ?? 0);
      const target = Number(ctx.params.targetSeconds ?? 300);
      return {
        slot: "hud.bottomRight",
        scene: "field",
        node: {
          kind: "panel",
          children: [
            {
              kind: "row",
              gap: 6,
              children: [
                { kind: "badge", label: "기록 " + clock, tone: sec <= target ? "info" : "warning" },
                ...(ctx.params.showSteps !== false ? [{ kind: "text" as const, value: String(steps) + "보", size: "xs" as const, tone: "muted" as const }] : []),
              ],
            },
          ],
        },
      };
    },
  },
  menuTabs: [
    {
      id: "splits",
      label: "스피드런",
      render(ctx) {
        const ms = Number(ctx.state.get("elapsedMs") ?? 0);
        const steps = Number(ctx.state.get("steps") ?? 0);
        const best = Number(ctx.globalMeta.get("bestMs") ?? 0);
        const splits = (ctx.state.get("splits") as { name: string; ms: number }[] | undefined) ?? [];
        const fmt = (v: number) => {
          const s = Math.floor(v / 1000);
          return String(Math.floor(s / 60)).padStart(2, "0") + ":" + String(s % 60).padStart(2, "0");
        };
        return {
          kind: "panel",
          title: "스피드런 기록",
          children: [
            {
              kind: "row",
              gap: 8,
              children: [
                { kind: "badge", label: "현재 " + fmt(ms), tone: "info" },
                { kind: "badge", label: "걸음 " + String(steps), tone: "default" },
                { kind: "badge", label: "최고 " + (best > 0 ? fmt(best) : "-"), tone: "success" },
              ],
            },
            {
              kind: "table",
              columns: ["구간", "시간"],
              rows: splits.length > 0 ? splits.map((s) => [s.name, fmt(s.ms)]) : [["기록 없음", "00:00"]],
            },
          ],
        };
      },
    },
  ],
});
`,
  },
  {
    id: "battle-combo-meter",
    title: "전투 콤보 & 배율 게이지",
    category: "battle",
    summary: "전투 중 아군 연속 타격 시 콤보가 누적되어 데미지 배율이 증가하고 상단 중앙 콤보 HUD를 표시.",
    phases: "Phase 1+2",
    source: `export default definePlugin({
  id: "battle-combo-meter",
  name: "전투 콤보 게이지",
  version: "1.0.0",
  author: "OPRN Starter",
  description: "전투에서 연속 공격할수록 데미지 배율이 오르고 피격 시 콤보가 초기화됩니다.",
  permissions: ["runtime:state", "runtime:battle", "runtime:hud"],
  params: {
    bonusPerCombo: { type: "number", label: "콤보당 증폭(%)", default: 10, min: 1, max: 50 },
    maxCombo: { type: "number", label: "최대 콤보", default: 10, min: 2, max: 30 },
  },
  commands: {
    boostCombo: {
      label: "콤보 충전",
      description: "현재 콤보 카운트를 즉시 올립니다.",
      args: { stacks: { type: "number", label: "증가량", default: 3, min: 1, max: 20 } },
      run(ctx, args) {
        const max = Number(ctx.params.maxCombo ?? 10);
        const cur = Number(ctx.state.get("combo") ?? 0);
        ctx.state.set("inBattle", true);
        ctx.state.set("combo", Math.min(max, cur + Number(args.stacks ?? 3)));
      },
    },
  },
  hooks: {
    onBattleStart(ctx) {
      ctx.state.set("inBattle", true);
      ctx.state.set("combo", 0);
    },
    onModifyDamage(ctx, payload) {
      const max = Number(ctx.params.maxCombo ?? 10);
      const stepPct = Number(ctx.params.bonusPerCombo ?? 10);
      const cur = Number(ctx.state.get("combo") ?? 0);
      if (payload.attackerSide === "actor") {
        if (payload.damage <= 0) return payload.damage;
        const next = Math.min(max, cur + 1);
        ctx.state.set("combo", next);
        const mult = 1 + (next * stepPct) / 100;
        return Math.round(payload.damage * mult);
      }
      if (payload.targetSide === "actor" && payload.damage > 0) {
        ctx.state.set("combo", Math.max(0, Math.floor(cur / 2)));
      }
      return payload.damage;
    },
    onBattleEnd(ctx) {
      ctx.state.set("inBattle", false);
      ctx.state.set("combo", 0);
    },
    onHud(ctx) {
      const combo = Number(ctx.state.get("combo") ?? 0);
      const inBattle = ctx.state.get("inBattle") === true;
      if (!inBattle && combo <= 0) return null;
      const max = Number(ctx.params.maxCombo ?? 10);
      const bonus = combo * Number(ctx.params.bonusPerCombo ?? 10);
      return {
        slot: "hud.topRight",
        scene: "battle",
        node: {
          kind: "panel",
          children: [
            {
              kind: "row",
              gap: 6,
              children: [
                { kind: "badge", label: String(combo) + " HIT", tone: combo >= 5 ? "danger" : "primary" },
                { kind: "text", value: "공격 +" + String(bonus) + "%", bold: true, tone: "primary", size: "sm" },
              ],
            },
            { kind: "bar", value: combo, max, tone: combo >= 5 ? "danger" : "primary", showNumbers: false },
          ],
        },
      };
    },
  },
});
`,
  },
  {
    id: "achievements-trophy",
    title: "도전과제 & 트로피 보드",
    category: "meta",
    summary: "첫 탐험·부자·첫 승리·엔딩 달성 업적을 영구 저장(globalMeta)하고 토스트 HUD + ESC 업적 탭 제공.",
    phases: "Phase 1+2",
    source: `export default definePlugin({
  id: "achievements-trophy",
  name: "도전과제 & 트로피",
  version: "1.0.0",
  author: "OPRN Starter",
  description: "플레이 기록에 따라 업적을 영구 해금하고 ESC 메뉴의 업적 보드와 좌측 하단 알림을 표시합니다.",
  permissions: ["runtime:state", "runtime:globalMeta", "runtime:battle", "runtime:hud", "runtime:menu"],
  params: {
    stepGoal: { type: "number", label: "첫 탐험 목표 걸음", default: 5, min: 1, max: 500 },
    goldGoal: { type: "number", label: "황금 지갑 목표 골드", default: 200, min: 10, max: 999999 },
  },
  commands: {
    unlockTrophy: {
      label: "업적 해금",
      description: "지정한 ID의 업적을 즉시 해금합니다.",
      args: {
        trophyId: {
          type: "select",
          label: "업적",
          default: "first_steps",
          options: [
            { value: "first_steps", label: "첫 발걸음" },
            { value: "first_victory", label: "첫 전투 승리" },
            { value: "gold_hoarder", label: "황금 지갑" },
            { value: "true_ending", label: "여정의 끝" },
          ],
        },
      },
      run(ctx, args) {
        const id = String(args.trophyId ?? "first_steps");
        const list = (ctx.globalMeta.get("unlocked") as string[] | undefined) ?? [];
        if (!list.includes(id)) {
          ctx.globalMeta.set("unlocked", [...list, id]);
          ctx.state.set("lastUnlocked", id);
          ctx.state.set("lastUnlockedUntil", Date.now() + 4500);
        }
      },
    },
  },
  hooks: {
    onNewGame(ctx) {
      ctx.state.set("steps", 0);
    },
    onStep(ctx) {
      const steps = Number(ctx.state.get("steps") ?? 0) + 1;
      ctx.state.set("steps", steps);
      const list = (ctx.globalMeta.get("unlocked") as string[] | undefined) ?? [];
      if (steps >= Number(ctx.params.stepGoal ?? 5) && !list.includes("first_steps")) {
        ctx.globalMeta.set("unlocked", [...list, "first_steps"]);
        ctx.state.set("lastUnlocked", "first_steps");
        ctx.state.set("lastUnlockedUntil", Date.now() + 4500);
      }
      const nextList = (ctx.globalMeta.get("unlocked") as string[] | undefined) ?? [];
      if (ctx.game.gold() >= Number(ctx.params.goldGoal ?? 200) && !nextList.includes("gold_hoarder")) {
        ctx.globalMeta.set("unlocked", [...nextList, "gold_hoarder"]);
        ctx.state.set("lastUnlocked", "gold_hoarder");
        ctx.state.set("lastUnlockedUntil", Date.now() + 4500);
      }
    },
    onBattleEnd(ctx, payload) {
      if (payload.result !== "victory") return;
      const list = (ctx.globalMeta.get("unlocked") as string[] | undefined) ?? [];
      if (!list.includes("first_victory")) {
        ctx.globalMeta.set("unlocked", [...list, "first_victory"]);
        ctx.state.set("lastUnlocked", "first_victory");
        ctx.state.set("lastUnlockedUntil", Date.now() + 4500);
      }
    },
    onEnding(ctx) {
      const list = (ctx.globalMeta.get("unlocked") as string[] | undefined) ?? [];
      if (!list.includes("true_ending")) {
        ctx.globalMeta.set("unlocked", [...list, "true_ending"]);
        ctx.state.set("lastUnlocked", "true_ending");
        ctx.state.set("lastUnlockedUntil", Date.now() + 4500);
      }
    },
    onHud(ctx) {
      const last = String(ctx.state.get("lastUnlocked") ?? "");
      const until = Number(ctx.state.get("lastUnlockedUntil") ?? 0);
      if (!last || (until > 0 && Date.now() > until)) return null;
      const titles: Record<string, string> = {
        first_steps: "첫 발걸음",
        first_victory: "첫 전투 승리",
        gold_hoarder: "황금 지갑",
        true_ending: "여정의 끝",
      };
      return {
        slot: "hud.topCenter",
        scene: "field",
        node: {
          kind: "panel",
          children: [
            {
              kind: "row",
              gap: 6,
              children: [
                { kind: "badge", label: "업적 달성", tone: "primary" },
                { kind: "text", value: titles[last] ?? last, bold: true, size: "xs" },
              ],
            },
          ],
        },
      };
    },
  },
  menuTabs: [
    {
      id: "trophies",
      label: "업적",
      render(ctx) {
        const unlocked = new Set((ctx.globalMeta.get("unlocked") as string[] | undefined) ?? []);
        const catalog = [
          { id: "first_steps", label: "첫 발걸음", sub: "필드를 탐험하기 시작함" },
          { id: "first_victory", label: "첫 전투 승리", sub: "몬스터와의 첫 전투에서 승리" },
          { id: "gold_hoarder", label: "황금 지갑", sub: "목표 골드 이상 보유" },
          { id: "true_ending", label: "여정의 끝", sub: "엔딩 1회 이상 달성" },
        ];
        return {
          kind: "panel",
          title: "도전과제 보드",
          children: [
            { kind: "bar", label: "달성률", value: unlocked.size, max: catalog.length, tone: "success", showNumbers: true },
            {
              kind: "list",
              items: catalog.map((c) => ({
                id: c.id,
                label: c.label,
                sublabel: c.sub,
                badge: unlocked.has(c.id) ? "달성" : "잠김",
                selected: unlocked.has(c.id),
              })),
            },
          ],
        };
      },
    },
  ],
});
`,
  },
  {
    id: "dynamic-bounty-board",
    title: "현상수배 & 의뢰 게시판",
    category: "field",
    summary: "전투 승리 시 현상금 의뢰가 자동 진행되고, ESC 의뢰 탭과 Phase 4 DB 보상 설정 탭을 함께 제공.",
    phases: "Phase 1+2+4",
    source: `export default definePlugin({
  id: "dynamic-bounty-board",
  name: "현상수배 게시판",
  version: "1.0.0",
  author: "OPRN Starter",
  description: "토벌 의뢰를 수주하고 전투 승리로 카운트를 채워 골드 보상을 받는 의뢰 시스템입니다.",
  permissions: ["runtime:state", "runtime:battle", "runtime:hud", "runtime:menu", "editor:read", "editor:writeDb"],
  params: {
    defaultRewardGold: { type: "number", label: "기본 의뢰 보상(G)", default: 250, min: 10, max: 99999 },
    defaultKillsNeeded: { type: "number", label: "필요 토벌 횟수", default: 3, min: 1, max: 50 },
  },
  commands: {
    acceptBounty: {
      label: "현상수배 수주",
      args: {
        title: { type: "string", label: "의뢰명", default: "숲의 슬라임 소탕" },
        targetKills: { type: "number", label: "목표 횟수", default: 3, min: 1, max: 50 },
      },
      run(ctx, args) {
        ctx.state.set("activeTitle", String(args.title ?? "숲의 슬라임 소탕"));
        ctx.state.set("targetKills", Number(args.targetKills ?? ctx.params.defaultKillsNeeded ?? 3));
        ctx.state.set("kills", 0);
        ctx.state.set("claimed", false);
      },
    },
    claimReward: {
      label: "의뢰 보상 수령",
      run(ctx) {
        const kills = Number(ctx.state.get("kills") ?? 0);
        const target = Number(ctx.state.get("targetKills") ?? 3);
        if (kills >= target && ctx.state.get("claimed") !== true) {
          const reward = Number(ctx.pluginData.customReward ?? ctx.params.defaultRewardGold ?? 250);
          ctx.game.addGold(reward);
          ctx.state.set("claimed", true);
        }
      },
    },
  },
  hooks: {
    onNewGame(ctx) {
      ctx.state.set("activeTitle", "초원 몬스터 3회 토벌");
      ctx.state.set("targetKills", Number(ctx.params.defaultKillsNeeded ?? 3));
      ctx.state.set("kills", 0);
      ctx.state.set("claimed", false);
    },
    onBattleEnd(ctx, payload) {
      if (payload.result !== "victory") return;
      const target = Number(ctx.state.get("targetKills") ?? 3);
      const next = Math.min(target, Number(ctx.state.get("kills") ?? 0) + 1);
      ctx.state.set("kills", next);
    },
    onHud(ctx) {
      const title = String(ctx.state.get("activeTitle") ?? "");
      if (!title || ctx.state.get("claimed") === true) return null;
      const kills = Number(ctx.state.get("kills") ?? 0);
      const target = Number(ctx.state.get("targetKills") ?? 3);
      return {
        slot: "hud.bottomLeft",
        scene: "field",
        node: {
          kind: "panel",
          children: [
            { kind: "text", value: "의뢰: " + title, bold: true, size: "xs" },
            { kind: "bar", label: "진행", value: kills, max: target, tone: kills >= target ? "success" : "info", showNumbers: true },
          ],
        },
      };
    },
  },
  menuTabs: [
    {
      id: "bounties",
      label: "의뢰",
      render(ctx) {
        const title = String(ctx.state.get("activeTitle") ?? "수주한 의뢰 없음");
        const kills = Number(ctx.state.get("kills") ?? 0);
        const target = Number(ctx.state.get("targetKills") ?? 3);
        const reward = Number(ctx.pluginData.customReward ?? ctx.params.defaultRewardGold ?? 250);
        const claimed = ctx.state.get("claimed") === true;
        return {
          kind: "panel",
          title: "현상수배 게시판",
          children: [
            { kind: "text", value: title, bold: true },
            { kind: "bar", label: "토벌 현황", value: kills, max: target, tone: kills >= target ? "success" : "info", showNumbers: true },
            { kind: "badge", label: claimed ? "보상 수령 완료" : "예상 보상 " + String(reward) + "G", tone: claimed ? "muted" : "warning" },
            ...(kills >= target && !claimed ? [{ kind: "button" as const, label: "보상 받기", actionId: "claim", tone: "primary" as const }] : []),
          ],
        };
      },
      onAction(ctx, actionId) {
        if (actionId === "claim" && ctx.state.get("claimed") !== true) {
          const reward = Number(ctx.pluginData.customReward ?? ctx.params.defaultRewardGold ?? 250);
          ctx.game.addGold(reward);
          ctx.state.set("claimed", true);
        }
      },
    },
  ],
  editor: {
    tabs: [
      {
        id: "bounty-config",
        label: "의뢰 보상 설정",
        render(ctx) {
          const data = ctx.getPluginData();
          const reward = Number(data.customReward ?? ctx.params.defaultRewardGold ?? 250);
          return {
            kind: "col",
            gap: 8,
            children: [
              { kind: "badge", label: "현재 커스텀 보상: " + String(reward) + "G", tone: "warning" },
              {
                kind: "row",
                gap: 6,
                children: [
                  { kind: "button", label: "보상 +100G", actionId: "incReward", tone: "primary" },
                  { kind: "button", label: "기본값 복원", actionId: "resetReward" },
                ],
              },
            ],
          };
        },
        onAction(ctx, actionId) {
          const data = ctx.getPluginData();
          const cur = Number(data.customReward ?? ctx.params.defaultRewardGold ?? 250);
          if (actionId === "incReward") ctx.setPluginData({ ...data, customReward: cur + 100 });
          if (actionId === "resetReward") ctx.setPluginData({ ...data, customReward: Number(ctx.params.defaultRewardGold ?? 250) });
        },
      },
    ],
  },
});
`,
  },
  {
    id: "balance-auditor",
    title: "전투 밸런스 & DB 감사관",
    category: "editor",
    summary: "Phase 4 에디터 전용: 맵·DB 통계를 대시보드 탭에 표시하고 리포트 내보내기·린트·AI 도구를 제공.",
    phases: "Phase 4",
    source: `export default definePlugin({
  id: "balance-auditor",
  name: "밸런스 & DB 감사관",
  version: "1.0.0",
  author: "OPRN Starter",
  description: "프로젝트의 맵·캐릭터·적·아이템·스킬 규모를 요약하고 밸런스 감사 리포트와 린트 검사를 제공합니다.",
  permissions: ["editor:read", "editor:writeDb", "editor:lint", "editor:filePicker", "editor:aiTools"],
  editor: {
    actions: {
      exportReport: {
        label: "밸런스 감사 리포트 저장",
        description: "프로젝트 DB/맵 요약 마크다운 파일을 내보냅니다.",
        run(ctx) {
          const s = ctx.getProjectSummary();
          const actors = ctx.listDatabase("actors");
          const enemies = ctx.listDatabase("enemies");
          const items = ctx.listDatabase("items");
          const skills = ctx.listDatabase("skills");
          const md = [
            "# " + s.title + " 밸런스 감사 리포트",
            "- 맵 수: " + String(s.mapIds.length),
            "- 액터: " + String(actors.length) + " / 적: " + String(enemies.length),
            "- 아이템: " + String(items.length) + " / 스킬: " + String(skills.length),
            "- 스위치: " + String(s.switchCount) + " / 변수: " + String(s.variableCount),
          ].join("\\n");
          ctx.saveTextFile("balance-audit.md", md, "text/markdown;charset=utf-8");
          return { summary: "밸런스 감사 리포트를 저장했습니다 (적 " + String(enemies.length) + "종, 아이템 " + String(items.length) + "종)." };
        },
      },
    },
    tabs: [
      {
        id: "balance-dashboard",
        label: "DB 규모 대시보드",
        render(ctx) {
          const s = ctx.getProjectSummary();
          const actors = ctx.listDatabase("actors");
          const enemies = ctx.listDatabase("enemies");
          const items = ctx.listDatabase("items");
          const skills = ctx.listDatabase("skills");
          const data = ctx.getPluginData();
          return {
            kind: "col",
            gap: 8,
            children: [
              {
                kind: "row",
                gap: 6,
                wrap: true,
                children: [
                  { kind: "badge", label: "맵 " + String(s.mapIds.length), tone: "info" },
                  { kind: "badge", label: "파티 " + String(actors.length), tone: "primary" },
                  { kind: "badge", label: "몬스터 " + String(enemies.length), tone: "danger" },
                  { kind: "badge", label: "아이템 " + String(items.length), tone: "success" },
                  { kind: "badge", label: "스킬 " + String(skills.length), tone: "warning" },
                ],
              },
              {
                kind: "table",
                columns: ["항목", "수량", "비고"],
                rows: [
                  ["맵", String(s.mapIds.length), "전체 등록 맵"],
                  ["적/트룹", String(enemies.length) + " / " + String(ctx.listDatabase("troops").length), "전투 콘텐츠"],
                  ["스위치/변수", String(s.switchCount) + " / " + String(s.variableCount), "상태 슬롯"],
                ],
              },
              { kind: "text", value: "최근 감사 메모: " + String(data.lastAuditNote ?? "(아직 기록 없음)"), size: "xs", tone: "muted" },
              { kind: "button", label: "밸런스 감사 완료 도장 찍기", actionId: "markAudited", tone: "primary" },
            ],
          };
        },
        onAction(ctx, actionId) {
          if (actionId === "markAudited") {
            const s = ctx.getProjectSummary();
            ctx.setPluginData({
              ...ctx.getPluginData(),
              lastAuditNote: "감사 완료 (맵 " + String(s.mapIds.length) + ", 아이템 " + String(s.itemCount) + ")",
            });
          }
        },
      },
    ],
    lint(ctx) {
      const issues: { code: string; severity: "info" | "warning"; message: string }[] = [];
      const maps = ctx.listMaps();
      for (const m of maps) {
        if (m.eventCount === 0) {
          issues.push({
            code: "empty-map-events",
            severity: "info",
            message: "이벤트가 0개인 맵이 있습니다: " + m.name + " (" + m.id + ")",
          });
        }
      }
      if (ctx.listDatabase("enemies").length === 0) {
        issues.push({ code: "no-enemies", severity: "warning", message: "등록된 몬스터가 0종입니다." });
      }
      return issues;
    },
    aiTools: [
      {
        name: "audit_balance_metrics",
        description: "Return counts of maps, actors, enemies, troops, items, and skills for balance analysis.",
        mode: "read",
        run(ctx) {
          const s = ctx.getProjectSummary();
          return {
            title: s.title,
            maps: s.mapIds.length,
            actors: ctx.listDatabase("actors").length,
            enemies: ctx.listDatabase("enemies").length,
            troops: ctx.listDatabase("troops").length,
            items: ctx.listDatabase("items").length,
            skills: ctx.listDatabase("skills").length,
          };
        },
      },
    ],
  },
});
`,
  },
];
