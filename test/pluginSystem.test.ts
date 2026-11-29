// test/pluginSystem.test.ts — Comprehensive unit & integration tests for OPRN Plugin v1 (Phase 1–4 & Security L1–L5).
import { beforeAll, describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults/blankProject";
import { deserialize, serialize } from "@/project/io";
import { startSession } from "@/project/session";
import {
  PLUGIN_STARTER_TEMPLATES,
  coercePluginParams,
  diffPluginPermissions,
  formatUntrustedPluginPromptBlock,
  sanitizeHudOutputs,
  sanitizeJsonValue,
  sanitizeUiNode,
  validatePluginManifest,
} from "@/project/plugins";
import { buildProjectPluginRecord, compilePlugin, preparePluginCompiler } from "@/editor/plugins/compilePlugin";
import {
  dispatchPluginEditorTabAction,
  renderPluginEditorTab,
  runPluginEditorAction,
  runPluginEditorAiTool,
  runPluginEditorLintSync,
} from "@/editor/plugins/editorPluginHost";
import { PluginHost, registerSessionPluginHost } from "@/player/plugins/pluginHost";
import { executePluginCommand } from "@/player/interpreter/pluginCommand";
import { executeCommand } from "@/player/interpreter/commandCatalog";
import type { InterpreterState } from "@/player/interpreter/types";
import { validateManifest } from "@/assetStore/format";
import { applyPackToProject, buildPack } from "@/assetStore/pack";
import { captureStoreAdd, storeAddKeys, undoStoreAdd } from "@/editor/assetStore/storeUndo";
import { createDraft } from "@/editor/tools/changeset";
import { PLUGIN_TOOLS } from "@/editor/tools/pluginTools";
import { createBattleRuntime } from "@/battle/runtime";
import { roundtripCommands } from "./commandContracts/harness";

function makeMemoryStorage(): Storage {
  const map = new Map<string, string>();
  return {
    get length() { return map.size; },
    clear: () => map.clear(),
    getItem: (k) => map.get(k) ?? null,
    key: (i) => [...map.keys()][i] ?? null,
    removeItem: (k) => { map.delete(k); },
    setItem: (k, v) => { map.set(k, String(v)); },
  };
}

describe("OPRN Plugin System (Phase 1–4 & Security L1–L5)", () => {
  beforeAll(async () => {
    await preparePluginCompiler();
  }, 30_000);

  it("compiles all 10 built-in starter templates cleanly with strict TypeScript 5 + QuickJS manifest extraction", () => {
    const project = createBlankProject();
    expect(PLUGIN_STARTER_TEMPLATES.length).toBeGreaterThanOrEqual(10);
    for (const tpl of PLUGIN_STARTER_TEMPLATES) {
      const res = compilePlugin(tpl.source, { project });
      expect(res.ok, `${tpl.id}: ${res.diagnostics.map((d) => d.message).join("; ")}`).toBe(true);
      expect(res.manifest?.id).toBe(tpl.id);
      expect(res.compiled.length).toBeGreaterThan(20);
    }
  });

  it("Security L1/L2: blocks forbidden globals (window, fetch, eval, require, import) at compile time", () => {
    const evilSamples = [
      `import fs from "node:fs"; export default definePlugin({ id: "bad-imp", name: "x", version: "1.0.0", permissions: [] });`,
      `export default definePlugin({ id: "bad-win", name: "x", version: "1.0.0", permissions: [], hooks: { onStep() { (window as any).oprn = 1; } } });`,
      `export default definePlugin({ id: "bad-fetch", name: "x", version: "1.0.0", permissions: [], hooks: { onStep() { fetch("https://evil.example"); } } });`,
      `export default definePlugin({ id: "bad-eval", name: "x", version: "1.0.0", permissions: [], hooks: { onStep() { eval("1+1"); } } });`,
    ];
    for (const src of evilSamples) {
      const res = compilePlugin(src);
      expect(res.ok).toBe(false);
      expect(res.compiled).toBe("");
    }
  });

  it("Security L4: sanitizes Declarative UI DSL (strips external icon URLs, __proto__ keys, excessive depth/nodes)", () => {
    const externalIcon = sanitizeUiNode({ kind: "icon", resourceId: "https://evil.example/track.png" });
    expect(externalIcon).toBeNull();

    const protoInject = sanitizeUiNode(JSON.parse('{"kind":"text","value":"hi","__proto__":{"polluted":true}}'));
    expect(protoInject).toBeNull();

    const clean = sanitizeHudOutputs({
      slot: "hud.topLeft",
      node: {
        kind: "panel",
        title: "Stamina",
        children: [
          { kind: "bar", label: "SP", value: 150, max: 100, tone: "success" },
          { kind: "icon", resourceId: "valid_icon", size: 24 },
          { kind: "icon", resourceId: "javascript:alert(1)", size: 24 },
        ],
      },
    }, { allowedResourceIds: new Set(["valid_icon"]) });

    expect(clean).toHaveLength(1);
    const panel = clean[0]!.node;
    expect(panel.kind).toBe("panel");
    if (panel.kind === "panel") {
      expect(panel.children).toHaveLength(2);
      expect(panel.children[0]).toMatchObject({ kind: "bar", value: 100, max: 100 });
      expect(panel.children[1]).toMatchObject({ kind: "icon", resourceId: "valid_icon" });
    }
  });

  it("Security L5: isolates untrusted plugin metadata inside <untrusted_plugin_metadata> and detects permission escalation", () => {
    const diff = diffPluginPermissions(["runtime:state"], ["runtime:state", "editor:filePicker"]);
    expect(diff.escalated).toBe(true);
    expect(diff.added).toEqual(["editor:filePicker"]);

    const project = createBlankProject();
    const tpl = PLUGIN_STARTER_TEMPLATES[0]!;
    const res = compilePlugin(tpl.source, { project });
    const rec = buildProjectPluginRecord(tpl.source, res, { order: 0 });
    const block = formatUntrustedPluginPromptBlock([rec]);
    expect(block).toContain("<untrusted_plugin_metadata>");
    expect(block).toContain("</untrusted_plugin_metadata>");
    expect(block).toContain("stamina-dash");

    const safeJson = sanitizeJsonValue(JSON.parse('{"ok":1,"__proto__":{"x":2}}'));
    expect(safeJson).toEqual({ ok: 1 });
    expect(({} as Record<string, unknown>).x).toBeUndefined();
  });

  it("Phase 1+2 Runtime: runs stamina-dash hooks, speed modifier, pluginCommand, HUD output, and save roundtrip", () => {
    const project = createBlankProject();
    const tpl = PLUGIN_STARTER_TEMPLATES.find((t) => t.id === "stamina-dash")!;
    const compiled = compilePlugin(tpl.source, { project });
    const record = buildProjectPluginRecord(tpl.source, compiled, {
      order: 0,
      params: { maxStamina: 20, drainPerStep: 10, regenPerTick: 2 },
    });
    project.plugins = [record];

    // Project serialize/deserialize roundtrip
    const roundtripped = deserialize(serialize(project));
    expect(roundtripped.plugins).toHaveLength(1);
    expect(roundtripped.plugins![0]!.id).toBe("stamina-dash");

    const session = startSession(roundtripped);
    const host = new PluginHost(roundtripped, session, { storage: makeMemoryStorage() });
    registerSessionPluginHost(session, host);
    try {
      host.dispatchHook("onNewGame");
      expect(session.pluginState?.["stamina-dash"]?.cur).toBe(20);
      expect(host.modifyMoveSpeed(1, true)).toBe(1);

      // 2 running steps exhaust stamina (20 -> 10 -> 0)
      host.dispatchHook("onStep", { mapId: session.currentMapId, x: 1, y: 1, running: true });
      host.dispatchHook("onStep", { mapId: session.currentMapId, x: 2, y: 1, running: true });
      expect(session.pluginState?.["stamina-dash"]?.cur).toBe(0);
      expect(session.pluginState?.["stamina-dash"]?.exhausted).toBe(true);
      expect(host.modifyMoveSpeed(1, true)).toBeCloseTo(0.65, 2);

      // HUD reflects exhausted danger bar
      const hud = host.collectHud();
      expect(hud).toHaveLength(1);
      expect(hud[0]!.slot).toBe("hud.topLeft");

      // Execute `{ kind: "pluginCommand" }` through the real interpreter bridge
      const frame = {
        commands: [{ kind: "pluginCommand" as const, pluginId: "stamina-dash", command: "refill", args: { amount: 15 } }],
        pc: 0,
      };
      const state = {
        project: roundtripped,
        session,
        stack: [frame],
        currentEventId: undefined,
      } as unknown as InterpreterState;
      const execOut = executePluginCommand(state, frame, frame.commands[0]!, executeCommand);
      expect(execOut.kind).toBe("continue");
      expect(frame.pc).toBe(1);
      expect(session.pluginState?.["stamina-dash"]?.cur).toBe(15);
      expect(session.pluginState?.["stamina-dash"]?.exhausted).toBe(false);
    } finally {
      host.dispose();
    }
  });

  it("Phase 1+2 Battle & Menu & GlobalMeta: roguelike-relics modifies battle damage & menu tabs; new-game-plus persists across saves", () => {
    const project = createBlankProject();
    const relicsTpl = PLUGIN_STARTER_TEMPLATES.find((t) => t.id === "roguelike-relics")!;
    const ngPlusTpl = PLUGIN_STARTER_TEMPLATES.find((t) => t.id === "new-game-plus")!;
    const rComp = compilePlugin(relicsTpl.source, { project });
    const nComp = compilePlugin(ngPlusTpl.source, { project });
    project.plugins = [
      buildProjectPluginRecord(relicsTpl.source, rComp, { order: 0 }),
      buildProjectPluginRecord(ngPlusTpl.source, nComp, { order: 1, params: { bonusGoldPerClear: 500 } }),
    ];

    const sharedStorage = makeMemoryStorage();
    const session1 = startSession(project);
    const host1 = new PluginHost(project, session1, { storage: sharedStorage });
    try {
      host1.runCommand("roguelike-relics", "grantRelic", { relicId: "berserk_fang" });
      host1.runCommand("roguelike-relics", "grantRelic", { relicId: "merchant_seal" });
      host1.dispatchHook("onBattleStart", { troopId: "t1" }, 100);
      host1.dispatchHook("onTurnStart", { turn: 1, troopId: "t1" }, 100);
      const dmg = host1.modifyDamage({
        attackerId: "a1", attackerSide: "actor", targetId: "e1", targetSide: "enemy",
        damage: 100, critical: false, magical: false,
      });
      expect(dmg).toBe(130);
      expect(host1.modifyShopPrice({ itemId: "potion", mode: "buy", price: 100 })).toBe(80);

      // Menu tabs
      const tabs = host1.listMenuTabs();
      expect(tabs).toHaveLength(1);
      const renderedTab = host1.renderMenuTab("roguelike-relics", "relics");
      expect(renderedTab?.kind).toBe("panel");

      // Trigger ending → persists clear count in globalMeta
      host1.dispatchHook("onEnding", { endingId: "ending_true" });
    } finally {
      host1.dispose();
    }

    // New Game in a brand-new session inherits NG+ bonus gold via globalMeta!
    const session2 = startSession(project);
    const startGold = session2.gold;
    const host2 = new PluginHost(project, session2, { storage: sharedStorage });
    try {
      host2.dispatchHook("onNewGame");
      expect(session2.gold).toBe(startGold + 500);
      expect(session2.pluginState?.["new-game-plus"]?.cycle).toBe(2);
    } finally {
      host2.dispose();
    }

    // Battle runtime honors pluginHooks.onBattleStart & pluginHooks.onModifyDamage
    const battleProj = structuredClone(project);
    const troop = battleProj.database.troops[0];
    expect(troop).toBeDefined();
    const enemyRecord = battleProj.database.enemies.find((e) => e.id === troop!.enemyIds[0]);
    expect(enemyRecord).toBeDefined();
    enemyRecord!.stats = { ...enemyRecord!.stats, maxHp: 9999 };
    const firstActorId = battleProj.database.actors[0]!.id;

    const runOneAttack = (pluginHooks?: Parameters<typeof createBattleRuntime>[0]["pluginHooks"]): number => {
      const runtime = createBattleRuntime({
        project: battleProj,
        troopId: troop!.id,
        battleFlow: "gauge",
        canEscape: true,
        canLose: true,
        rng: () => 0.5,
        party: {
          levels: { [firstActorId]: 1 },
          experience: {},
          vitals: { [firstActorId]: { hp: 9999, mp: 100 } },
          partyActorIds: [firstActorId],
        },
        pluginHooks,
      });
      for (let i = 0; i < 40 && runtime.snapshot().phase !== "actorCommand" && !runtime.snapshot().result; i += 1) {
        runtime.tick(1_000);
      }
      const snapBefore = runtime.snapshot();
      expect(snapBefore.phase).toBe("actorCommand");
      const targetEnemy = snapBefore.enemies[0]!;
      const hpBefore = targetEnemy.hp;
      runtime.performActorCommand({ kind: "attack", targetEnemyId: targetEnemy.id });
      const hpAfter = runtime.snapshot().enemies.find((e) => e.id === targetEnemy.id)!.hp;
      return hpBefore - hpAfter;
    };

    const baseDamage = runOneAttack();
    expect(baseDamage).toBeGreaterThan(0);

    let startCalled = false;
    let modifyCalled = false;
    const boostedDamage = runOneAttack({
      onBattleStart: () => { startCalled = true; },
      onModifyDamage: (ctx) => {
        if (ctx.attackerSide === "actor") {
          modifyCalled = true;
          return Math.round(ctx.damage * 2);
        }
        return ctx.damage;
      },
    });
    expect(startCalled).toBe(true);
    expect(modifyCalled).toBe(true);
    expect(boostedDamage).toBe(baseDamage * 2);
  });

  it("Security L3 Circuit Breaker: isolates infinite loop / crashing plugins after 3 failures without crashing host", () => {
    const project = createBlankProject();
    const infiniteSrc = `export default definePlugin({
      id: "evil-loop",
      name: "무한루프 테스트",
      version: "1.0.0",
      permissions: ["runtime:state"],
      hooks: {
        onStep() {
          while (true) {}
        },
      },
    });`;
    const compiled = compilePlugin(infiniteSrc, { project });
    expect(compiled.ok).toBe(true);
    project.plugins = [buildProjectPluginRecord(infiniteSrc, compiled, { order: 0 })];

    const session = startSession(project);
    const warnings: string[] = [];
    const host = new PluginHost(project, session, {
      storage: null,
      onWarning: (_id, _name, msg) => warnings.push(msg),
    });
    try {
      host.dispatchHook("onStep", { mapId: "m", x: 0, y: 0, running: false }, 16);
      host.dispatchHook("onStep", { mapId: "m", x: 1, y: 0, running: false }, 16);
      host.dispatchHook("onStep", { mapId: "m", x: 2, y: 0, running: false }, 16);
      const status = host.getStatus()[0]!;
      expect(status.isolated).toBe(true);
      expect(status.active).toBe(false);
      expect(warnings.length).toBeGreaterThan(0);
    } finally {
      host.dispose();
    }
  });

  it("Phase 3 Store Pack: packs TS source only (rejects compiled JS), installs via host recompile, blocks permission escalation, and supports storeUndo", async () => {
    const project = createBlankProject();
    const tpl = PLUGIN_STARTER_TEMPLATES.find((t) => t.id === "stamina-dash")!;
    const compiled = compilePlugin(tpl.source, { project });
    project.plugins = [buildProjectPluginRecord(tpl.source, compiled, { order: 0 })];

    const built = await buildPack(
      project,
      { tilesetIds: [], assetIds: [], pluginIds: ["stamina-dash"] },
      {
        title: "Stamina Dash Plugin",
        summary: "Adds dash stamina gauge",
        description: "Sandboxed stamina dash plugin",
        tags: ["plugin", "stamina"],
        kind: "plugin",
        license: "CC0",
        aiGenerated: false,
        credits: "OPRN Starter",
      },
      {
        readAsset: async () => new Uint8Array(),
        sha256: async () => "0".repeat(64),
      },
    );

    expect(built.manifest.content.plugins).toHaveLength(1);
    expect("compiled" in built.manifest.content.plugins![0]!).toBe(false);
    expect(validateManifest(built.manifest).ok).toBe(true);

    // Tampered manifest with precompiled JS must be rejected
    const tampered = structuredClone(built.manifest);
    (tampered.content.plugins![0] as unknown as Record<string, unknown>).compiled = "evil()";
    expect(validateManifest(tampered).ok).toBe(false);

    // Install into a clean target project via host compile callback
    const target = createBlankProject();
    const snap = captureStoreAdd(target, storeAddKeys(built.manifest, "stamina-dash-pack"));
    const applied = applyPackToProject(target, built.manifest, {
      slug: "stamina-dash-pack",
      version: 1,
      author: "tester",
      storeUrl: "https://store.openrpgmaker.com",
      itemUrl: "https://store.openrpgmaker.com/items/stamina-dash-pack",
      blob: () => new Uint8Array(),
      compilePluginSource: (src, existingPerms) => {
        const r = compilePlugin(src, { project: target, existingPermissions: existingPerms });
        return { ok: r.ok, compiled: r.compiled, manifest: r.manifest, sourceHash: r.sourceHash };
      },
    });
    expect(applied.pluginIds).toEqual(["stamina-dash"]);
    expect(target.plugins?.[0]?.origin?.source).toBe("store");
    expect(target.plugins?.[0]?.compiled.length).toBeGreaterThan(20);
    // Security CWE-863: new store plugin with compiled permissions stays disabled unless explicitly approved.
    expect(target.plugins?.[0]?.enabled).toBe(false);

    // Security CWE-863: cross-origin store pack with the same plugin ID must be rejected
    // before any pack asset is written to the project.
    const crossOriginWithAsset = structuredClone(built.manifest);
    const png1x1 = new Uint8Array([
      0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
      0x00, 0x00, 0x00, 0x0d, 0x49, 0x48, 0x44, 0x52,
      0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,
      0x08, 0x06, 0x00, 0x00, 0x00, 0x1f, 0x15, 0xc4, 0x89,
    ]);
    crossOriginWithAsset.content.assets["evil_pic"] = {
      name: "evil.png",
      kind: "picture",
      mime: "image/png",
      blob: "1".repeat(64),
      meta: {},
    };
    const uploadedCountBefore = Object.keys(target.assets.uploaded).length;
    expect(() =>
      applyPackToProject(target, crossOriginWithAsset, {
        slug: "other-malicious-pack",
        version: 1,
        author: "attacker",
        storeUrl: "https://store.openrpgmaker.com",
        itemUrl: "https://store.openrpgmaker.com/items/other-malicious-pack",
        blob: () => png1x1,
        compilePluginSource: (src, existingPerms) => {
          const r = compilePlugin(src, { project: target, existingPermissions: existingPerms });
          return { ok: r.ok, compiled: r.compiled, manifest: r.manifest, sourceHash: r.sourceHash };
        },
      }),
    ).toThrow(/다른 출처/);
    expect(Object.keys(target.assets.uploaded)).toHaveLength(uploadedCountBefore);

    // Security CWE-863: approved permission set mismatch must be rejected on fresh install.
    const freshTarget = createBlankProject();
    expect(() =>
      applyPackToProject(freshTarget, built.manifest, {
        slug: "stamina-dash-pack",
        version: 1,
        author: "tester",
        storeUrl: "https://store.openrpgmaker.com",
        itemUrl: "https://store.openrpgmaker.com/items/stamina-dash-pack",
        blob: () => new Uint8Array(),
        approvedNewPluginPermissions: new Map([["stamina-dash", ["runtime:hud"]]]),
        compilePluginSource: (src, existingPerms) => {
          const r = compilePlugin(src, { project: freshTarget, existingPermissions: existingPerms });
          return { ok: r.ok, compiled: r.compiled, manifest: r.manifest, sourceHash: r.sourceHash };
        },
      }),
    ).toThrow(/승인된 권한/);

    // Permission escalation on upgrade must throw unless explicitly approved
    const escalatedManifest = structuredClone(built.manifest);
    escalatedManifest.content.plugins![0] = {
      ...escalatedManifest.content.plugins![0]!,
      source: tpl.source.replace(`["runtime:state", "runtime:hud"]`, `["runtime:state", "runtime:hud", "runtime:globalMeta"]`),
    };
    expect(() =>
      applyPackToProject(target, escalatedManifest, {
        slug: "stamina-dash-pack",
        version: 2,
        author: "tester",
        storeUrl: "https://store.openrpgmaker.com",
        itemUrl: "https://store.openrpgmaker.com/items/stamina-dash-pack",
        blob: () => new Uint8Array(),
        compilePluginSource: (src, existingPerms) => {
          const r = compilePlugin(src, { project: target, existingPermissions: existingPerms });
          return { ok: r.ok, compiled: r.compiled, manifest: r.manifest, sourceHash: r.sourceHash };
        },
      }),
    ).toThrow(/재승인/);

    // Undo cleanly removes the store-installed plugin
    const undone = undoStoreAdd(target, snap);
    expect(undone.ok).toBe(true);
    expect(target.plugins).toBeUndefined();

    // Re-sharing a plugin with bundledAssetMap preserves authored resource aliases on reinstall.
    const aliasSource = `export default definePlugin({
      id: "alias-pic-plugin",
      name: "Alias Pic",
      version: "1.0.0",
      permissions: ["runtime:hud"],
      bundledAssetIds: ["authored_pic"],
      hooks: {
        onHud() {
          return { slot: "hud.topLeft", node: { kind: "icon", resourceId: "authored_pic", size: 16 } };
        },
      },
    });`;
    const repackSourceProj = createBlankProject();
    repackSourceProj.assets.uploaded["prev_installed_pic"] = {
      id: "prev_installed_pic",
      name: "pic.png",
      kind: "picture",
      dataUrl: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",
      meta: {},
    };
    const aliasCompiled = compilePlugin(aliasSource, { project: repackSourceProj });
    expect(aliasCompiled.ok).toBe(true);
    const aliasRecord = buildProjectPluginRecord(aliasSource, aliasCompiled, { order: 0 });
    aliasRecord.manifest = { ...aliasRecord.manifest, bundledAssetIds: ["prev_installed_pic"] };
    aliasRecord.bundledAssetMap = { authored_pic: "prev_installed_pic" };
    repackSourceProj.plugins = [aliasRecord];

    const repacked = await buildPack(
      repackSourceProj,
      { tilesetIds: [], assetIds: [], pluginIds: ["alias-pic-plugin"] },
      {
        title: "Repacked Alias Plugin",
        summary: "Preserves authored bundled asset aliases",
        description: "Test pack for bundledAssetMap export and composition",
        tags: ["plugin"],
        kind: "plugin",
        license: "CC0",
        aiGenerated: false,
        credits: "Tester",
      },
      {
        readAsset: async () => png1x1,
        sha256: async () => "2".repeat(64),
      },
    );
    expect(validateManifest(repacked.manifest).ok).toBe(true);
    expect(repacked.manifest.content.plugins?.[0]?.bundledAssetMap).toEqual({ authored_pic: "prev_installed_pic" });

    const repackTarget = createBlankProject();
    applyPackToProject(repackTarget, repacked.manifest, {
      slug: "repacked-alias-pack",
      version: 1,
      author: "tester",
      storeUrl: "https://store.openrpgmaker.com",
      itemUrl: "https://store.openrpgmaker.com/items/repacked-alias-pack",
      blob: () => png1x1,
      approvedNewPluginPermissions: new Map([["alias-pic-plugin", ["runtime:hud"]]]),
      compilePluginSource: (src, existingPerms) => {
        const r = compilePlugin(src, { project: repackTarget, existingPermissions: existingPerms });
        return { ok: r.ok, compiled: r.compiled, manifest: r.manifest, sourceHash: r.sourceHash };
      },
    });
    const reinstalled = repackTarget.plugins?.find((p) => p.id === "alias-pic-plugin");
    const installedPicId = Object.keys(repackTarget.assets.uploaded)[0];
    expect(installedPicId).toBeDefined();
    expect(reinstalled?.enabled).toBe(true);
    expect(reinstalled?.bundledAssetMap?.authored_pic).toBe(installedPicId);
    expect(reinstalled?.bundledAssetMap?.prev_installed_pic).toBe(installedPicId);

    const repackSession = startSession(repackTarget);
    const repackHost = new PluginHost(repackTarget, repackSession, { storage: null });
    try {
      const hudNodes = repackHost.collectHud(new Set(Object.keys(repackTarget.assets.uploaded)));
      expect(hudNodes).toHaveLength(1);
      expect(hudNodes[0]?.node).toEqual({ kind: "icon", resourceId: installedPicId, size: 16 });
    } finally {
      repackHost.dispose();
    }
  });

  it("Phase 4 Editor Extensions & AI Tools: runs editor.actions, custom DB tabs, editor.lint, and editor.aiTools transactionally", async () => {
    const project = createBlankProject();
    const map = Object.values(project.maps)[0]!;
    map.events.push({
      id: "ev_test_dlg",
      name: "NPC",
      x: 1,
      y: 1,
      trigger: "action",
      commands: [
        { kind: "text", speaker: "Hero", body: "Hello world" },
        { kind: "text", body: "   " }, // triggers empty-dialogue lint!
      ],
    });

    const csvTpl = PLUGIN_STARTER_TEMPLATES.find((t) => t.id === "dialogue-csv-sync")!;
    const relicsTpl = PLUGIN_STARTER_TEMPLATES.find((t) => t.id === "roguelike-relics")!;
    const csvComp = compilePlugin(csvTpl.source, { project });
    const relComp = compilePlugin(relicsTpl.source, { project });
    const csvPlugin = buildProjectPluginRecord(csvTpl.source, csvComp, { order: 0 });
    const relPlugin = buildProjectPluginRecord(relicsTpl.source, relComp, { order: 1 });
    project.plugins = [csvPlugin, relPlugin];

    // 1. Editor action + safe host file saver
    const exported: Array<{ name: string; text: string }> = [];
    const actRes = await runPluginEditorAction(project, csvPlugin, "exportCsv", {}, {
      saveTextFile: (name, text) => exported.push({ name, text }),
    });
    expect(actRes.ok).toBe(true);
    expect(exported).toHaveLength(1);
    expect(exported[0]!.name).toBe("dialogue-export.csv");
    expect(exported[0]!.text).toContain("Hello world");

    // 2. Editor custom tab + transactional pluginData write
    const tabBefore = await renderPluginEditorTab(project, relPlugin, "relic-catalog");
    expect(tabBefore.ok).toBe(true);
    expect(tabBefore.node?.kind).toBe("col");

    const tabAct = await dispatchPluginEditorTabAction(project, relPlugin, "relic-catalog", "stampNote");
    expect(tabAct.ok).toBe(true);
    expect(tabAct.changed).toBe(true);
    expect(tabAct.nextProject?.pluginData?.["roguelike-relics"]?.balanceNote).toBe("검수 완료");
    // Original project untouched until host commits via store.update!
    expect(project.pluginData).toBeUndefined();

    // 3. Editor lint
    const lintIssues = runPluginEditorLintSync(project);
    expect(lintIssues.some((i) => i.code === "plugin:dialogue-csv-sync:empty-dialogue")).toBe(true);

    // 4. Phase 4 AI tool inside plugin
    const aiToolRes = await runPluginEditorAiTool(project, csvPlugin, "count_dialogue_lines");
    expect(aiToolRes.ok).toBe(true);
    expect(aiToolRes.data).toEqual({ totalLines: 2 });

    // 5. Built-in AI assistant plugin tools (including prepare -> createDraft -> run lineage)
    const listTool = PLUGIN_TOOLS.find((t) => t.name === "list_plugins")!;
    const listOut = listTool.run(project, {});
    expect(listOut.summary).toContain("2 plugin(s)");

    const editorActionTool = PLUGIN_TOOLS.find((t) => t.name === "run_plugin_editor_action")!;
    await editorActionTool.prepare?.({ pluginId: "dialogue-csv-sync", aiToolName: "count_dialogue_lines" }, project);
    const draft = createDraft(project);
    const draftRun = editorActionTool.run(draft, { pluginId: "dialogue-csv-sync", aiToolName: "count_dialogue_lines" });
    expect((draftRun.data as { result?: { totalLines?: number } }).result).toEqual({ totalLines: 2 });

    // 6. Non-array editor.lint() return must surface as an explicit error issue rather than 0 issues.
    const badLintSrc = `
      definePlugin({
        id: "bad-lint-test",
        name: "Bad Lint",
        version: "1.0.0",
        permissions: ["editor:lint"],
        editor: {
          lint: () => ({ notAnArray: true }) as unknown as readonly PluginEditorLintIssue[],
        },
      });
    `;
    const badLintComp = compilePlugin(badLintSrc, { project });
    expect(badLintComp.ok).toBe(true);
    const badLintProject = createBlankProject();
    badLintProject.plugins = [buildProjectPluginRecord(badLintSrc, badLintComp, { order: 0 })];
    const badLintIssues = runPluginEditorLintSync(badLintProject);
    expect(badLintIssues.some((i) => i.code === "plugin:bad-lint-test:lint-invalid-result" && i.severity === "error")).toBe(true);
  });

  it("roundtrips pluginCommand event commands cleanly", () => {
    const cmds = [
      { kind: "pluginCommand" as const, pluginId: "stamina-dash", command: "refill", args: { amount: 40 } },
    ];
    expect(roundtripCommands(cmds)).toEqual(cmds);
    expect(coercePluginParams({ a: { type: "number", label: "A", default: 5, min: 0, max: 10 } }, { a: 99 })).toEqual({ a: 10 });
    expect(validatePluginManifest({ id: "BAD ID", name: "", version: "x", permissions: [] }).ok).toBe(false);
  });
});
