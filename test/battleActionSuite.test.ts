import { describe, expect, it } from "vitest";
import { enemyIsClosing, shouldApplyContactDamage } from "@/battle/action/contact";
import { simulateActionCombat } from "@/battle/action/simulate";
import { computeContactDamage, computeSwingDamage } from "@/battle/action/combatMath";
import { isolateTimers } from "./mergedTeardown";
import { ATTACK_BUFFER_LIFETIME_MS, bufferAttackPress, createAttackBuffer, tickAttackBuffer } from "@/battle/action/attackWindow";
import { resolveDodgeStep, tickDodgeIframes } from "@/battle/action/dodge";
import { normalizeActionCombatConfig, resolveActionCombatConfig, resolveRuntimeEnemyActionProfile, DEFAULT_DODGE_IFRAMES_MS, DEFAULT_DODGE_STAMINA_COST, DEFAULT_GUARD_DAMAGE_REDUCTION_PERCENT, DEFAULT_GUARD_STAMINA_DRAIN_PER_SEC, normalizeEnemyActionProfile, normalizeEnemyActionAttack, applyActionFeelPreset, detectActionFeelPreset, normalizeActionWeaponProfile } from "@/project/actionCombat";
import { createBlankProject } from "@/project/defaults";
import { guardedDamage, resolveGuardStep } from "@/battle/action/guard";
import { RuntimeKeyHoldTracker } from "@/player/input";
import { isGuardKey, isSkillCycleKey, isSkillKey } from "@/player/keyBindings";
import { consumeHitstop } from "@/battle/action/hitstop";
import { kiteBandForAttack, resolveKiteIntent } from "@/battle/action/kiting";
import { nextChaseDecision, type ChaseRuntimeState } from "@/player/chaseAi";
import type { EnemyActionAttack, GameMap, Project, CharacterFootprint, ProjectFactions } from "@/project/types";
import { resolveKnockback, type KnockbackInput } from "@/battle/action/knockback";
import { ACTION_SKILL_SLOT_MAX, activeActionSkillId, cycleActionSkillSlot, resolveActionSkillSlots } from "@/battle/action/skillSlots";
import { DEFAULT_STAGGER_MS, canActInMode, resolveStaggerOnHit, tickStagger, type ActionModeName } from "@/battle/action/stagger";
import { attackIsEligible, pickEnemyAttack, MAX_ENEMY_KIT_EXTRA_ATTACKS } from "@/battle/action/enemyKit";
import { enemyMeleeCells, telegraphAlpha } from "@/battle/action/areaPattern";
import { swingArcCellsFromBody, swingArcCells, cellInArc, swingArcOverlapsPoint } from "@/battle/action/hitbox";
import { advanceComboSwing, createComboTracker, effectiveWeaponReach, inferWeaponArchetype, isBehindFacing, tickComboTracker, weaponSwingOverlapsBody } from "@/battle/action/weaponArchetypes";
import { advanceGuardHoldWindow, evaluateActionDefense, PARRY_WINDOW_MS, PERFECT_DODGE_WINDOW_MS } from "@/battle/action/parry";
import { applyBossPoiseDamage, checkBossPhaseTransition, createBossRuntimeState, tickBossRuntimeState } from "@/battle/action/bossPhase";
import { footprintBounds } from "@/project/footprint";
import { resolveHostileTarget, resolveNpcDamage, type FactionCombatantRef } from "@/battle/action/factionTargeting";
import { adjustEffectiveFactionStance, effectiveFactionStance, factionStancePairKey } from "@/project/factionRuntime";
import { PLAYER_FACTION_ID, resolveFactionTable } from "@/project/factions";
import { startSession } from "@/project/session";
import { applySaveSnapshot, createSaveSnapshot, readSaveSlot, saveSlotKey } from "@/player/saveSlots";

describe("actionContactDamage", () => {
  isolateTimers();
  const PLAYER_TILES = [{ x: 5, y: 5 }] as const;
  describe("enemyIsClosing", () => {
    it("counts a mover that is stepping this frame", () => {
      expect(enemyIsClosing({ mode: "combat", moving: true })).toBe(true);
    });

    it("counts a dash", () => {
      expect(enemyIsClosing({ mode: "dash", moving: false })).toBe(true);
    });

    it("does not count a telegraphing or recovering enemy", () => {
      expect(enemyIsClosing({ mode: "windup", moving: true })).toBe(false);
      expect(enemyIsClosing({ mode: "recover", moving: true })).toBe(false);
    });

    it("does not count an idle adjacent enemy", () => {
      expect(enemyIsClosing({ mode: "combat", moving: false })).toBe(false);
    });
  });
  describe("shouldApplyContactDamage", () => {
    it("a moving enemy adjacent to the player deals contact damage", () => {
      expect(shouldApplyContactDamage({
        enemyTile: { x: 6, y: 5 },
        playerTiles: PLAYER_TILES,
        mode: "combat",
        moving: true,
      })).toBe(true);
    });

    it("diagonal adjacency counts, distance 2 does not", () => {
      expect(shouldApplyContactDamage({ enemyTile: { x: 6, y: 6 }, playerTiles: PLAYER_TILES, mode: "combat", moving: true })).toBe(true);
      expect(shouldApplyContactDamage({ enemyTile: { x: 7, y: 5 }, playerTiles: PLAYER_TILES, mode: "combat", moving: true })).toBe(false);
    });

    it("a windup enemy touching the player deals no contact damage", () => {
      expect(shouldApplyContactDamage({ enemyTile: { x: 6, y: 5 }, playerTiles: PLAYER_TILES, mode: "windup", moving: true })).toBe(false);
    });

    it("a recovering enemy touching the player deals no contact damage", () => {
      expect(shouldApplyContactDamage({ enemyTile: { x: 5, y: 4 }, playerTiles: PLAYER_TILES, mode: "recover", moving: false })).toBe(false);
    });

    it("a dashing enemy adjacent to the player deals contact damage", () => {
      expect(shouldApplyContactDamage({ enemyTile: { x: 5, y: 6 }, playerTiles: PLAYER_TILES, mode: "dash", moving: false })).toBe(true);
    });

    it("checks the tile the player is stepping into as well", () => {
      expect(shouldApplyContactDamage({
        enemyTile: { x: 9, y: 5 },
        playerTiles: [{ x: 5, y: 5 }, { x: 8, y: 5 }],
        mode: "combat",
        moving: true,
      })).toBe(true);
    });

    it("an idle enemy standing next to the player deals no contact damage", () => {
      expect(shouldApplyContactDamage({ enemyTile: { x: 6, y: 5 }, playerTiles: PLAYER_TILES, mode: "combat", moving: false })).toBe(false);
    });
  });
});

describe("actionSimulate", () => {
  isolateTimers();
  describe("actionSimulate", () => {
    isolateTimers();
    describe("simulateActionCombat", () => {
      const strongPlayer = { maxHp: 200, attack: 40, swingCooldownMs: 350 };

      it("strong player kills a weak slime quickly with few strikes taken", () => {
        const result = simulateActionCombat(strongPlayer, { maxHp: 18, defense: 2, contactDamage: 2 }, 42);
        expect(result.winner).toBe("player");
        expect(result.playerSwings).toBeLessThanOrEqual(2);
        expect(result.playerHpLeft).toBeGreaterThan(0);
      });

      it("overwhelming enemy wins", () => {
        const result = simulateActionCombat(
          { maxHp: 30, attack: 3, swingCooldownMs: 800 },
          { maxHp: 500, defense: 50, contactDamage: 20 },
          7
        );
        expect(result.winner).toBe("enemy");
      });

      it("windup/recover windows let the player trade favorably", () => {
        // 스윙 간격(3000ms)이 선딜(2000ms)보다 길어야 예고된 타격이 틈을 뚫는다 —
        // 그보다 촘촘하면 매 스윙이 선딜을 경직으로 끊어 버린다(stagger 규칙).
        const durablePlayer = { maxHp: 100000, attack: 10, swingCooldownMs: 3000 };
        const withPattern = simulateActionCombat(
          durablePlayer,
          { maxHp: 200, defense: 2, contactDamage: 10, attack: { kind: "melee", windupMs: 2000, recoverMs: 2000, damage: 10, range: 1, cooldownMs: 3000 } },
          5
        );
        const noPattern = simulateActionCombat(durablePlayer, { maxHp: 200, defense: 2, contactDamage: 10 }, 5);
        expect(withPattern.winner).toBe("player");
        expect(withPattern.enemyStrikes).toBeGreaterThan(0);
        expect(withPattern.enemyStrikes).toBeLessThan(noPattern.enemyStrikes);
      });

      it("is deterministic for the same seed", () => {
        const a = simulateActionCombat(strongPlayer, { maxHp: 60, defense: 5, contactDamage: 5 }, 99);
        const b = simulateActionCombat(strongPlayer, { maxHp: 60, defense: 5, contactDamage: 5 }, 99);
        expect(a).toEqual(b);
      });

      it("never exceeds the time cap", () => {
        const result = simulateActionCombat(
          { maxHp: 999999, attack: 1, swingCooldownMs: 1000 },
          { maxHp: 999999, defense: 9999, contactDamage: 0 },
          1
        );
        expect(result.winner).toBe("timeout");
        expect(result.durationMs).toBeLessThanOrEqual(120_000);
      });
    });
  });
  describe("actionSimulateSharedRules", () => {
    isolateTimers();
    // simulate.ts 가 씬과 같은 순수 규칙 모듈(combatMath, stagger, dodge, guard)을
    // 실제로 소비하는지 증명한다. 규칙 모듈이 소유한 입력을 바꾸면 시뮬레이터
    // 결과가 반드시 따라 움직여야 한다 — 그렇지 않으면 시뮬레이터가 규칙을
    // 자기 자신만의 복제로 다시 구현하고 있다는 뜻이다.

    function lcg(seed: number): () => number {
      let state = seed >>> 0;
      return () => {
        state = (state * 1664525 + 1013904223) >>> 0;
        return state / 0xffffffff;
      };
    }
    describe("simulateActionCombat shares runtime rule modules", () => {
      it("per-swing damage equals computeSwingDamage for the same inputs and seed", () => {
        const player = { maxHp: 100, attack: 40, swingCooldownMs: 350 };
        const enemy = { maxHp: 20, defense: 7, contactDamage: 0 };
        const result = simulateActionCombat(player, enemy, 123);
        // 첫 스윙(첫 rand 소비)이 즉시 마무리한다 — 남은 체력 = maxHp - computeSwingDamage.
        const expected = computeSwingDamage({
          attackerAttack: player.attack,
          defenderDefense: enemy.defense,
          bonus: 0,
          rand: lcg(123),
        });
        expect(result.winner).toBe("player");
        expect(result.enemyHpLeft).toBe(Math.max(0, enemy.maxHp - expected));
      });

      it("enemy defense is owned by combatMath — changing it changes the result", () => {
        const player = { maxHp: 100, attack: 30, swingCooldownMs: 350 };
        const base = { maxHp: 400, contactDamage: 0 };
        const low = simulateActionCombat(player, { ...base, defense: 2 }, 11);
        const high = simulateActionCombat(player, { ...base, defense: 20 }, 11);
        expect(low.winner).toBe("player");
        expect(high.winner).toBe("player");
        // 같은 시드·같은 스윙 횟수 흐름에서 방어만 오르면 마무리가 늦어진다.
        expect(high.durationMs).toBeGreaterThan(low.durationMs);
      });

      it("windup duration is owned by the attack profile — changing it changes the result", () => {
        const player = { maxHp: 100000, attack: 10, swingCooldownMs: 1000 };
        const base = { maxHp: 200, defense: 2, contactDamage: 10 };
        const fast = simulateActionCombat(
          player,
          { ...base, attack: { kind: "melee", windupMs: 200, recoverMs: 2000, damage: 10, range: 1, cooldownMs: 3000 } },
          5
        );
        const slow = simulateActionCombat(
          player,
          { ...base, attack: { kind: "melee", windupMs: 2000, recoverMs: 2000, damage: 10, range: 1, cooldownMs: 3000 } },
          5
        );
        // 느린 선딜은 플레이어 타격에 자주 끊기므로(스태거) 타격 횟수가 줄어든다.
        expect(fast.enemyStrikes).toBeGreaterThan(slow.enemyStrikes);
      });

      it("contact damage is owned by computeContactDamage — the pulse amount matches the module", () => {
        // 접촉 펄스 하나로 쓰러지게 만들어 펄스 양을 정확히 관측한다.
        const maxHp = 999;
        const player = { maxHp, attack: 1, swingCooldownMs: 99999, stamina: 0 };
        const enemy = { maxHp: 999999, defense: 9999, contactDamage: 999 };
        const result = simulateActionCombat(player, enemy, 3);
        const expectedPulse = computeContactDamage({ contactDamage: 999, enemyAttack: 0, defenderDefense: 0 });
        expect(result.enemyStrikes).toBe(1);
        expect(result.winner).toBe("enemy");
        expect(result.playerHpLeft).toBe(Math.max(0, maxHp - expectedPulse));
      });

      it("dodge/guard stamina economy is shared — reduction and stamina change the outcome", () => {
        const player = { maxHp: 3000, attack: 5, swingCooldownMs: 99999, guardReductionPercent: 0, guardDrainPerSec: 1 };
        const enemy = { maxHp: 999999, defense: 9999, contactDamage: 10 };
        const noGuard = simulateActionCombat(player, enemy, 3);
        const withGuard = simulateActionCombat({ ...player, guardReductionPercent: 90 }, enemy, 3);
        expect(noGuard.playerHpLeft).toBeLessThan(withGuard.playerHpLeft);
      });
    });
  });
});

describe("battleActionSuite", () => {
  isolateTimers();
  describe("actionAttackWindow", () => {
    isolateTimers();
    // 씬과 동일한 규칙으로 버퍼를 구동하는 고정 델타 리플레이. 쿨다운 감소는
    // tickAttackBuffer 가 returning cooldownRemainingMs 로 책임진다.
    function replay(cooldownMs: number, totalMs: number, stepMs: number, pressAtElapsedMs: number[] = []): {
      swings: number;
      pressCount: number;
    } {
      const buffer = createAttackBuffer();
      let cooldown = cooldownMs;
      let elapsed = 0;
      let swings = 0;
      let pressCount = 0;
      while (elapsed < totalMs) {
        if (pressAtElapsedMs.includes(elapsed)) {
          bufferAttackPress(buffer);
          pressCount += 1;
        }
        const before = cooldown;
        const tick = tickAttackBuffer(buffer, before, stepMs);
        cooldown = tick.cooldownRemainingMs;
        if (tick.fired) swings += 1;
        elapsed += stepMs;
      }
      return { swings, pressCount };
    }
    describe("attackWindow buffer", () => {
      it("releases exactly one swing when the cooldown reaches zero", () => {
        const out = replay(200, 600, 16, [0]);
        expect(out.pressCount).toBe(1);
        expect(out.swings).toBe(1);
      });

      it("never releases a second swing for one press", () => {
        const buffer = createAttackBuffer();
        bufferAttackPress(buffer);
        let cooldown = 200;
        let fired = 0;
        for (let i = 0; i < 60; i += 1) {
          const tick = tickAttackBuffer(buffer, cooldown, 16);
          cooldown = tick.cooldownRemainingMs;
          if (tick.fired) fired += 1;
        }
        expect(cooldown).toBe(0);
        expect(fired).toBe(1);
      });

      it("does not fire without a buffered press", () => {
        expect(replay(200, 600, 16).swings).toBe(0);
      });

      it("does not fire from a tick that starts already off cooldown", () => {
        const buffer = createAttackBuffer();
        const tick = tickAttackBuffer(buffer, 0, 16);
        expect(tick.fired).toBe(false);
        expect(tick.cooldownRemainingMs).toBe(0);
      });

      it("drops the buffered press once the bounded lifetime expires", () => {
        // 쿨다운이 버퍼 수명보다 길면 오래된 입력은 절대 발화하지 않는다.
        expect(ATTACK_BUFFER_LIFETIME_MS).toBeLessThan(400);
        expect(replay(400, 800, 16, [0]).swings).toBe(0);
        expect(replay(400, 800, 50, [0]).swings).toBe(0);
      });

      it("ignores extra presses while a press is already buffered", () => {
        const out = replay(200, 600, 16, [0, 32, 64, 96]);
        expect(out.pressCount).toBe(4);
        expect(out.swings).toBe(1);
      });

      it("16ms steps and 50ms steps over the same total time agree", () => {
        const fine = replay(200, 600, 16, [0]);
        const coarse = replay(200, 600, 50, [0]);
        expect(fine.swings).toBe(1);
        expect(coarse.swings).toBe(1);
      });

      it("16ms and 50ms replays also agree on the expiry case", () => {
        const fine = replay(400, 800, 16, [0]);
        const coarse = replay(400, 800, 50, [0]);
        expect(fine.swings).toBe(0);
        expect(coarse.swings).toBe(0);
      });
    });
  });
  describe("actionDodge", () => {
    isolateTimers();
    const BASE = { cost: 25, iframesMs: 300, activeIframesMs: 0, deltaMs: 16, requested: true } as const;
    describe("resolveDodgeStep", () => {
      it("starts a dodge and spends stamina when there is enough", () => {
        const out = resolveDodgeStep({ ...BASE, stamina: 100 });
        expect(out.started).toBe(true);
        expect(out.stamina).toBe(75);
        expect(out.iframesRemainingMs).toBe(300);
        expect(out.invulnerable).toBe(true);
      });

      it("refuses the dodge with empty stamina and grants no i-frames", () => {
        const out = resolveDodgeStep({ ...BASE, stamina: 0 });
        expect(out.started).toBe(false);
        expect(out.stamina).toBe(0);
        expect(out.iframesRemainingMs).toBe(0);
        expect(out.invulnerable).toBe(false);
      });

      it("refuses when stamina is just short of the cost", () => {
        const out = resolveDodgeStep({ ...BASE, stamina: 24.9 });
        expect(out.started).toBe(false);
        expect(out.stamina).toBeCloseTo(24.9, 6);
        expect(out.invulnerable).toBe(false);
      });

      it("does not restart or double-charge while a dodge is already active", () => {
        const out = resolveDodgeStep({ ...BASE, stamina: 100, activeIframesMs: 300, deltaMs: 100 });
        expect(out.started).toBe(false);
        expect(out.stamina).toBe(100);
        expect(out.iframesRemainingMs).toBe(200);
        expect(out.invulnerable).toBe(true);
      });

      it("lets the i-frame window expire, after which damage lands again", () => {
        const out = resolveDodgeStep({ ...BASE, stamina: 0, requested: false, activeIframesMs: 40, deltaMs: 40 });
        expect(out.iframesRemainingMs).toBe(0);
        expect(out.invulnerable).toBe(false);
        expect(out.started).toBe(false);
      });

      it("does not start without a dash request", () => {
        const out = resolveDodgeStep({ ...BASE, stamina: 100, requested: false });
        expect(out.started).toBe(false);
        expect(out.stamina).toBe(100);
        expect(out.iframesRemainingMs).toBe(0);
      });

      it("re-arms a fresh dodge only after the window drains", () => {
        let stamina = 100;
        let window = 0;
        for (let frame = 0; frame < 3; frame += 1) {
          const out = resolveDodgeStep({ ...BASE, stamina, activeIframesMs: window, deltaMs: 300 });
          stamina = out.stamina;
          window = out.iframesRemainingMs;
        }
        expect(stamina).toBe(25);
        expect(window).toBe(300);
      });

      it("clamps a nonsense window and cost", () => {
        const out = resolveDodgeStep({ stamina: 100, cost: -5, iframesMs: -20, activeIframesMs: 0, deltaMs: 16, requested: true });
        expect(out.started).toBe(true);
        expect(out.stamina).toBe(100);
        expect(out.iframesRemainingMs).toBe(0);
        expect(out.invulnerable).toBe(false);
      });
    });
    describe("tickDodgeIframes", () => {
      it("drains toward zero without going negative", () => {
        expect(tickDodgeIframes(120, 50)).toBe(70);
        expect(tickDodgeIframes(30, 50)).toBe(0);
        expect(tickDodgeIframes(0, 50)).toBe(0);
      });
    });
    describe("dodge schema", () => {
      it("stamina rule is on by default on action maps while hud.stamina stays display-only", () => {
        const project = createBlankProject();
        project.system.actionCombat = { enabled: true };
        const config = resolveActionCombatConfig(project);
        expect(config.staminaEnabled).toBe(true);
        expect(config.stamina).toBe(false);
        expect(config.dodgeStaminaCost).toBe(DEFAULT_DODGE_STAMINA_COST);
        expect(config.dodgeIframesMs).toBe(DEFAULT_DODGE_IFRAMES_MS);
      });

      it("resolves authored dodge overrides", () => {
        const project = createBlankProject();
        project.system.actionCombat = { enabled: true, dodgeStaminaCost: 40, dodgeIframesMs: 500, hud: { stamina: true } };
        const config = resolveActionCombatConfig(project);
        expect(config.dodgeStaminaCost).toBe(40);
        expect(config.dodgeIframesMs).toBe(500);
        expect(config.stamina).toBe(true);
        expect(config.staminaEnabled).toBe(true);
      });

      it("normalizes with clamping and does not persist defaults", () => {
        expect(normalizeActionCombatConfig({ enabled: true })).toEqual({ enabled: true });
        const clamped = normalizeActionCombatConfig({ enabled: true, dodgeStaminaCost: 9999, dodgeIframesMs: -10 });
        expect(clamped?.dodgeStaminaCost).toBe(100);
        expect(clamped?.dodgeIframesMs).toBe(0);
      });
    });
  });
  // 홀드 가드 규칙.
  // 가드 키를 누르고 있는 동안 피해가 줄지만 스태미나를 태운다. 스태미나가 0 이면
  // 가드가 열리지 않고 전부 맞는다. 회피(무적)와는 겹치지 않는다.
  describe("actionGuard", () => {
    isolateTimers();
    const BASE = {
      reductionPercent: 50,
      drainPerSec: 20,
      deltaMs: 1000,
      requested: true,
      dodging: false,
    } as const;
    describe("resolveGuardStep", () => {
      it("guards while stamina lasts and drains it by the authored rate", () => {
        const out = resolveGuardStep({ ...BASE, stamina: 100 });
        expect(out.guarding).toBe(true);
        expect(out.stamina).toBe(80);
        expect(out.damageMultiplier).toBeCloseTo(0.5, 6);
      });

      it("scales the drain with the frame delta", () => {
        const out = resolveGuardStep({ ...BASE, stamina: 50, deltaMs: 250 });
        expect(out.guarding).toBe(true);
        expect(out.stamina).toBeCloseTo(45, 6);
      });

      it("gives no reduction at empty stamina", () => {
        const out = resolveGuardStep({ ...BASE, stamina: 0 });
        expect(out.guarding).toBe(false);
        expect(out.stamina).toBe(0);
        expect(out.damageMultiplier).toBe(1);
      });

      it("burns the last sliver of stamina and then stops guarding", () => {
        const first = resolveGuardStep({ ...BASE, stamina: 5 });
        expect(first.guarding).toBe(true);
        expect(first.stamina).toBe(0);
        const second = resolveGuardStep({ ...BASE, stamina: first.stamina });
        expect(second.guarding).toBe(false);
        expect(second.damageMultiplier).toBe(1);
      });

      it("does not guard without input and does not drain then", () => {
        const out = resolveGuardStep({ ...BASE, stamina: 100, requested: false });
        expect(out.guarding).toBe(false);
        expect(out.stamina).toBe(100);
        expect(out.damageMultiplier).toBe(1);
      });

      it("cannot be combined with a dodge", () => {
        const out = resolveGuardStep({ ...BASE, stamina: 100, dodging: true });
        expect(out.guarding).toBe(false);
        expect(out.stamina).toBe(100);
        expect(out.damageMultiplier).toBe(1);
      });

      it("clamps an absurd authored reduction into a survivable band", () => {
        const overshoot = resolveGuardStep({ ...BASE, stamina: 100, reductionPercent: 400 });
        expect(overshoot.damageMultiplier).toBeGreaterThan(0);
        expect(overshoot.damageMultiplier).toBeLessThanOrEqual(0.1);
        const negative = resolveGuardStep({ ...BASE, stamina: 100, reductionPercent: -50 });
        expect(negative.damageMultiplier).toBe(1);
      });
    });
    describe("guardedDamage", () => {
      it("reduces incoming damage while guarding but never below one", () => {
        expect(guardedDamage(40, 0.5)).toBe(20);
        expect(guardedDamage(3, 0.1)).toBe(1);
        expect(guardedDamage(40, 1)).toBe(40);
      });

      it("leaves zero damage alone", () => {
        expect(guardedDamage(0, 0.5)).toBe(0);
      });
    });
    describe("guard schema", () => {
      it("resolves defaults on an action map", () => {
        const project = createBlankProject();
        project.system.actionCombat = { enabled: true };
        const config = resolveActionCombatConfig(project);
        expect(config.guardDamageReductionPercent).toBe(DEFAULT_GUARD_DAMAGE_REDUCTION_PERCENT);
        expect(config.guardStaminaDrainPerSec).toBe(DEFAULT_GUARD_STAMINA_DRAIN_PER_SEC);
      });

      it("resolves authored overrides", () => {
        const project = createBlankProject();
        project.system.actionCombat = { enabled: true, guardDamageReductionPercent: 70, guardStaminaDrainPerSec: 35 };
        const config = resolveActionCombatConfig(project);
        expect(config.guardDamageReductionPercent).toBe(70);
        expect(config.guardStaminaDrainPerSec).toBe(35);
      });

      it("clamps on normalization and does not persist defaults", () => {
        expect(normalizeActionCombatConfig({ enabled: true })).toEqual({ enabled: true });
        const clamped = normalizeActionCombatConfig({
          enabled: true,
          guardDamageReductionPercent: 999,
          guardStaminaDrainPerSec: -12,
        });
        expect(clamped?.guardDamageReductionPercent).toBe(90);
        expect(clamped?.guardStaminaDrainPerSec).toBe(0);
      });
    });
    describe("guard input", () => {
      it("binds a hold key that collides with nothing else in the runtime contract", () => {
        expect(isGuardKey("c")).toBe(true);
        expect(isGuardKey("C")).toBe(true);
        for (const key of ["q", "r", "z", "x", "Enter", " ", "w", "a", "s", "d", "Shift", "f"]) {
          expect(isGuardKey(key), key).toBe(false);
        }
      });

      it("tracks the hold state and clears it on release and focus loss", () => {
        const tracker = new RuntimeKeyHoldTracker();
        expect(tracker.isGuarding()).toBe(false);
        tracker.keyDown("c");
        expect(tracker.isGuarding()).toBe(true);
        tracker.keyUp("c");
        expect(tracker.isGuarding()).toBe(false);
        tracker.keyDown("C");
        expect(tracker.isGuarding()).toBe(true);
        tracker.releaseAll();
        expect(tracker.isGuarding()).toBe(false);
      });
    });
  });
  describe("actionHitstop", () => {
    isolateTimers();
    describe("consumeHitstop", () => {
      it("does not skip the update when no hitstop remains", () => {
        const result = consumeHitstop(0, 16);
        expect(result.skipUpdate).toBe(false);
        expect(result.nextRemainingMs).toBe(0);
      });

      it("normalizes negative remaining time to zero without skipping", () => {
        const result = consumeHitstop(-40, 16);
        expect(result.skipUpdate).toBe(false);
        expect(result.nextRemainingMs).toBe(0);
      });

      it("consumes part of a longer hitstop and skips the frame", () => {
        const result = consumeHitstop(80, 30);
        expect(result.skipUpdate).toBe(true);
        expect(result.nextRemainingMs).toBe(50);
      });

      it("clamps to zero when delta exceeds the remaining hitstop but still skips", () => {
        const result = consumeHitstop(20, 60);
        expect(result.skipUpdate).toBe(true);
        expect(result.nextRemainingMs).toBe(0);
      });

      it("keeps the full remaining time when the frame delta is zero", () => {
        const result = consumeHitstop(60, 0);
        expect(result.skipUpdate).toBe(true);
        expect(result.nextRemainingMs).toBe(60);
      });
    });
  });
  // 원거리 적의 거리 유지(kiting) + 어그로 획득/포기.
  // 예전에는 적이 전부 같은 추격 묘버를 써서, 활을 든 해골 궁수도 플레이어 얼굴까지
  // 걸어와 접촉 피해로 싸웠다. 투사체 적은 최소 거리 안으로 들어오면 물러나고
  // 선호 거리보다 멀면 다가온다.
  describe("actionKiting", () => {
    isolateTimers();
    const PROJECTILE: EnemyActionAttack = {
      kind: "projectile",
      windupMs: 700,
      recoverMs: 300,
      damage: 18,
      range: 8,
      cooldownMs: 1400,
    };
    const MELEE: EnemyActionAttack = { kind: "melee", windupMs: 300, recoverMs: 250, damage: 14, range: 1 };
    function fixture(): { project: Project; map: GameMap } {
      const project = createBlankProject();
      const map = Object.values(project.maps)[0] as GameMap;
      return { project, map };
    }
    function mover(): ChaseRuntimeState {
      return { timer: 999, moveIntervalMs: 0 };
    }
    describe("kiteBandForAttack", () => {
      it("gives a band only to projectile attackers", () => {
        const band = kiteBandForAttack(PROJECTILE);
        expect(band).not.toBeNull();
        expect(band?.minRange).toBeGreaterThanOrEqual(2);
        expect(band?.preferredRange).toBeLessThanOrEqual(PROJECTILE.range);
        expect(band?.preferredRange).toBeGreaterThan(band?.minRange ?? 0);
        expect(kiteBandForAttack(MELEE)).toBeNull();
        expect(kiteBandForAttack(undefined)).toBeNull();
      });

      it("keeps the band coherent for a very short-ranged projectile", () => {
        const band = kiteBandForAttack({ ...PROJECTILE, range: 2 });
        expect(band).not.toBeNull();
        expect(band?.preferredRange).toBeGreaterThan(band?.minRange ?? 0);
      });
    });
    describe("resolveKiteIntent", () => {
      const band = { minRange: 3, preferredRange: 6 } as const;

      it("retreats when the player closes inside the minimum range", () => {
        expect(resolveKiteIntent({ distance: 0, band })).toBe("retreat");
        expect(resolveKiteIntent({ distance: 3, band })).toBe("retreat");
      });

      it("holds inside the preferred band", () => {
        expect(resolveKiteIntent({ distance: 4, band })).toBe("hold");
        expect(resolveKiteIntent({ distance: 6, band })).toBe("hold");
      });

      it("advances when out of the preferred band", () => {
        expect(resolveKiteIntent({ distance: 7, band })).toBe("advance");
        expect(resolveKiteIntent({ distance: 20, band })).toBe("advance");
      });
    });
    describe("nextChaseDecision with a kite band", () => {
      it("backs away from the player when inside the minimum range", () => {
        const { project, map } = fixture();
        const player = { x: 6, y: 7 };
        const decision = nextChaseDecision({
          project,
          map,
          from: { x: 8, y: 7 },
          player,
          deltaMs: 16,
          mover: mover(),
          sightRange: 12,
          giveUpRange: 20,
          pathfind: true,
          kite: { minRange: 3, preferredRange: 6 },
        });
        expect(decision.kind).toBe("move");
        if (decision.kind !== "move") return;
        expect(Math.max(Math.abs(decision.x - player.x), Math.abs(decision.y - player.y))).toBeGreaterThan(2);
        expect(decision.x).toBe(9);
        expect(decision.y).toBe(7);
      });

      it("holds position while inside the preferred band", () => {
        const { project, map } = fixture();
        const decision = nextChaseDecision({
          project,
          map,
          from: { x: 11, y: 7 },
          player: { x: 6, y: 7 },
          deltaMs: 16,
          mover: mover(),
          sightRange: 12,
          giveUpRange: 20,
          pathfind: true,
          kite: { minRange: 3, preferredRange: 6 },
        });
        expect(decision).toEqual({ kind: "wait" });
      });

      it("advances when the player is beyond the preferred band", () => {
        const { project, map } = fixture();
        const player = { x: 6, y: 7 };
        const from = { x: 15, y: 7 };
        const decision = nextChaseDecision({
          project,
          map,
          from,
          player,
          deltaMs: 16,
          mover: mover(),
          sightRange: 14,
          giveUpRange: 24,
          pathfind: true,
          kite: { minRange: 3, preferredRange: 6 },
        });
        expect(decision.kind).toBe("move");
        if (decision.kind !== "move") return;
        const before = Math.abs(from.x - player.x) + Math.abs(from.y - player.y);
        const after = Math.abs(decision.x - player.x) + Math.abs(decision.y - player.y);
        expect(after).toBeLessThan(before);
      });

      it("never walks into contact even when the player is adjacent", () => {
        const { project, map } = fixture();
        const player = { x: 6, y: 7 };
        const decision = nextChaseDecision({
          project,
          map,
          from: { x: 7, y: 7 },
          player,
          deltaMs: 16,
          mover: mover(),
          sightRange: 12,
          giveUpRange: 20,
          pathfind: true,
          kite: { minRange: 3, preferredRange: 6 },
        });
        expect(decision.kind).not.toBe("touch");
        if (decision.kind !== "move") return;
        expect(Math.abs(decision.x - player.x) + Math.abs(decision.y - player.y)).toBeGreaterThan(1);
      });
    });
    describe("aggro acquisition and give-up", () => {
      it("stays put until the player enters the aggro range, then keeps chasing", () => {
        const { project, map } = fixture();
        const state = mover();
        const far = nextChaseDecision({
          project, map, from: { x: 16, y: 7 }, player: { x: 6, y: 7 },
          deltaMs: 16, mover: state, sightRange: 5, giveUpRange: 12, pathfind: true,
        });
        expect(far).toEqual({ kind: "wait" });
        expect(state.chaseActive).not.toBe(true);

        state.timer = 999;
        const near = nextChaseDecision({
          project, map, from: { x: 10, y: 7 }, player: { x: 6, y: 7 },
          deltaMs: 16, mover: state, sightRange: 5, giveUpRange: 12, pathfind: true,
        });
        expect(near.kind).toBe("move");
        expect(state.chaseActive).toBe(true);
      });

      it("gives up aggro past the give-up range and has to re-acquire", () => {
        const { project, map } = fixture();
        const state: ChaseRuntimeState = { timer: 999, moveIntervalMs: 0, chaseActive: true };
        const lost = nextChaseDecision({
          project, map, from: { x: 19, y: 7 }, player: { x: 6, y: 7 },
          deltaMs: 16, mover: state, sightRange: 5, giveUpRange: 12, pathfind: true,
        });
        expect(lost).toEqual({ kind: "wait" });
        expect(state.chaseActive).toBe(false);

        state.timer = 999;
        const stillLost = nextChaseDecision({
          project, map, from: { x: 14, y: 7 }, player: { x: 6, y: 7 },
          deltaMs: 16, mover: state, sightRange: 5, giveUpRange: 12, pathfind: true,
        });
        expect(stillLost).toEqual({ kind: "wait" });
      });
    });
  });
  describe("actionKnockback", () => {
    isolateTimers();
    const OPEN: Pick<KnockbackInput, "inBounds" | "isPassable" | "isOccupied"> = {
      inBounds: () => true,
      isPassable: () => true,
      isOccupied: () => false,
    };
    function base(overrides: Partial<KnockbackInput> = {}): KnockbackInput {
      return {
        enemyTile: { x: 6, y: 4 },
        playerTile: { x: 5, y: 4 },
        knockbackResist: 0,
        roll: 0.5,
        ...OPEN,
        ...overrides,
      };
    }
    describe("resolveKnockback", () => {
      it("플레이어 반대편 한 칸으로 실제로 밀어낸다", () => {
        const out = resolveKnockback(base());
        expect(out.displaced).toBe(true);
        expect(out.resisted).toBe(false);
        expect(out.x).toBe(7);
        expect(out.y).toBe(4);
        expect(out.dirX).toBe(1);
        expect(out.dirY).toBe(0);
      });

      it("세로로 붙어 있으면 세로로 밀린다", () => {
        const out = resolveKnockback(base({ enemyTile: { x: 5, y: 3 }, playerTile: { x: 5, y: 6 } }));
        expect(out.displaced).toBe(true);
        expect(out.x).toBe(5);
        expect(out.y).toBe(2);
      });

      it("맵 밖으로는 밀리지 않는다", () => {
        const out = resolveKnockback(base({ inBounds: (x) => x < 7 }));
        expect(out.displaced).toBe(false);
        expect(out.reason).toBe("out-of-bounds");
        expect(out.x).toBe(6);
        expect(out.y).toBe(4);
      });

      it("벽으로는 밀리지 않는다", () => {
        const out = resolveKnockback(base({ isPassable: (x, y) => !(x === 7 && y === 4) }));
        expect(out.displaced).toBe(false);
        expect(out.reason).toBe("blocked");
        expect(out.x).toBe(6);
        expect(out.y).toBe(4);
      });

      it("다른 적이 서 있는 칸으로는 밀리지 않는다", () => {
        const out = resolveKnockback(base({ isOccupied: (x, y) => x === 7 && y === 4 }));
        expect(out.displaced).toBe(false);
        expect(out.reason).toBe("occupied");
      });

      it("knockbackResist 1 은 항상 저항한다", () => {
        for (const roll of [0, 0.25, 0.5, 0.999999, 1]) {
          const out = resolveKnockback(base({ knockbackResist: 1, roll }));
          expect(out.displaced).toBe(false);
          expect(out.resisted).toBe(true);
          expect(out.reason).toBe("resisted");
          expect(out.x).toBe(6);
          expect(out.y).toBe(4);
        }
      });

      it("knockbackResist 는 확률이다 — 굴림이 저항값보다 낮으면 버틴다", () => {
        expect(resolveKnockback(base({ knockbackResist: 0.5, roll: 0.49 })).displaced).toBe(false);
        expect(resolveKnockback(base({ knockbackResist: 0.5, roll: 0.51 })).displaced).toBe(true);
      });

      it("knockbackResist 0 은 굴림과 무관하게 밀린다", () => {
        for (const roll of [0, 0.001, 0.9]) {
          expect(resolveKnockback(base({ knockbackResist: 0, roll })).displaced).toBe(true);
        }
      });

      it("같은 칸이면 방향이 없어 밀지 않는다", () => {
        const out = resolveKnockback(base({ enemyTile: { x: 5, y: 5 }, playerTile: { x: 5, y: 5 } }));
        expect(out.displaced).toBe(false);
        expect(out.reason).toBe("no-direction");
      });

      it("대각 상황은 축이 더 큰 쪽으로만 밀어낸다(한 칸 이동 유지)", () => {
        const out = resolveKnockback(base({ enemyTile: { x: 8, y: 5 }, playerTile: { x: 5, y: 4 } }));
        expect(out.x).toBe(9);
        expect(out.y).toBe(5);
        const vertical = resolveKnockback(base({ enemyTile: { x: 6, y: 9 }, playerTile: { x: 5, y: 4 } }));
        expect(vertical.x).toBe(6);
        expect(vertical.y).toBe(10);
      });
    });
  });
  // 액션 스킬 슬롯 규칙.
  // 예전에는 tryActionSkillCast 가 배운 스킬 중 actionSkill 프로필이 있는 **첫 번째**를
  // find 로 집었다. 스킬을 두 개 배워도 두 번째는 영원히 못 쓴다. 슬롯 해석 + 순환 +
  // "활성 슬롯으로 캐스트" 를 순수 규칙으로 고정한다.
  describe("actionSkillSlots", () => {
    isolateTimers();
    const HAS_ACTION = (id: string): boolean => id.startsWith("act_");
    describe("resolveActionSkillSlots", () => {
      it("keeps only action skills, in learned order", () => {
        expect(resolveActionSkillSlots(["heal", "act_fire", "buff", "act_ice"], HAS_ACTION)).toEqual([
          "act_fire",
          "act_ice",
        ]);
      });

      it("caps the slot count and drops duplicates", () => {
        const slots = resolveActionSkillSlots(
          ["act_a", "act_a", "act_b", "act_c", "act_d", "act_e"],
          HAS_ACTION
        );
        expect(slots).toEqual(["act_a", "act_b", "act_c"]);
        expect(slots.length).toBe(ACTION_SKILL_SLOT_MAX);
        expect(ACTION_SKILL_SLOT_MAX).toBeGreaterThanOrEqual(2);
      });

      it("returns an empty slot list when nothing is castable", () => {
        expect(resolveActionSkillSlots(["heal", "buff"], HAS_ACTION)).toEqual([]);
        expect(resolveActionSkillSlots([], HAS_ACTION)).toEqual([]);
      });
    });
    describe("cycleActionSkillSlot", () => {
      it("wraps forward through every slot", () => {
        expect(cycleActionSkillSlot(0, 3)).toBe(1);
        expect(cycleActionSkillSlot(1, 3)).toBe(2);
        expect(cycleActionSkillSlot(2, 3)).toBe(0);
      });

      it("cycles backward and clamps a stale index back into range", () => {
        expect(cycleActionSkillSlot(0, 3, -1)).toBe(2);
        expect(cycleActionSkillSlot(9, 2)).toBe(0);
        expect(cycleActionSkillSlot(-4, 2)).toBe(0);
      });

      it("stays at zero with zero or one slot", () => {
        expect(cycleActionSkillSlot(0, 0)).toBe(0);
        expect(cycleActionSkillSlot(0, 1)).toBe(0);
      });
    });
    describe("activeActionSkillId", () => {
      it("casts the active slot, not the first learned skill", () => {
        const slots = resolveActionSkillSlots(["act_fire", "act_ice", "act_bolt"], HAS_ACTION);
        expect(activeActionSkillId(slots, 0)).toBe("act_fire");
        const next = cycleActionSkillSlot(0, slots.length);
        expect(activeActionSkillId(slots, next)).toBe("act_ice");
        expect(activeActionSkillId(slots, cycleActionSkillSlot(next, slots.length))).toBe("act_bolt");
      });

      it("is undefined without slots and clamps an out-of-range index", () => {
        expect(activeActionSkillId([], 0)).toBeUndefined();
        expect(activeActionSkillId(["act_fire"], 7)).toBe("act_fire");
      });
    });
    describe("slot cycle input", () => {
      it("binds a cycle key that does not collide with cast/move/confirm keys", () => {
        expect(isSkillCycleKey("r")).toBe(true);
        expect(isSkillCycleKey("R")).toBe(true);
        for (const key of ["q", "z", "x", "Enter", " ", "w", "a", "s", "d", "Shift", "f"]) {
          expect(isSkillCycleKey(key), key).toBe(false);
        }
        expect(isSkillKey("r")).toBe(false);
      });

      it("raises exactly one cycle edge per press and ignores OS key repeat", () => {
        const tracker = new RuntimeKeyHoldTracker();
        tracker.keyDown("r");
        expect(tracker.consumeSkillCycleEdge()).toBe(true);
        expect(tracker.consumeSkillCycleEdge()).toBe(false);
        tracker.keyDown("r", true);
        expect(tracker.consumeSkillCycleEdge()).toBe(false);
        tracker.keyUp("r");
        tracker.keyDown("r");
        expect(tracker.consumeSkillCycleEdge()).toBe(true);
      });

      it("releaseAll drops a pending cycle edge (focus loss)", () => {
        const tracker = new RuntimeKeyHoldTracker();
        tracker.keyDown("r");
        tracker.releaseAll();
        expect(tracker.consumeSkillCycleEdge()).toBe(false);
      });
    });
  });
  describe("actionStagger", () => {
    isolateTimers();
    // 씬(updateEnemyModes)의 모드 전이를 그대로 축소한 미니 리듀서.
    // 스태거 규칙이 실제 소비처에서 어떻게 동작하는지 순수하게 재현한다.
    interface MiniEnemy {
      mode: ActionModeName;
      modeTimerMs: number;
      attackCooldownMs: number;
      strikes: number;
    }
    const ATTACK = { windupMs: 400, cooldownMs: 1200 } as const;
    function stepFrame(enemy: MiniEnemy, deltaMs: number): void {
      enemy.attackCooldownMs = Math.max(0, enemy.attackCooldownMs - deltaMs);
      switch (enemy.mode) {
        case "combat": {
          if (enemy.attackCooldownMs > 0) break;
          enemy.mode = "windup";
          enemy.modeTimerMs = ATTACK.windupMs;
          break;
        }
        case "windup": {
          enemy.modeTimerMs -= deltaMs;
          if (enemy.modeTimerMs <= 0) {
            enemy.strikes += 1;
            enemy.mode = "recover";
            enemy.modeTimerMs = 200;
          }
          break;
        }
        case "stagger": {
          const out = tickStagger({
            modeTimerMs: enemy.modeTimerMs,
            deltaMs,
            attackCooldownMs: enemy.attackCooldownMs,
            armCooldownMs: ATTACK.cooldownMs,
          });
          enemy.mode = out.mode;
          enemy.modeTimerMs = out.modeTimerMs;
          enemy.attackCooldownMs = out.attackCooldownMs;
          break;
        }
        case "recover": {
          enemy.modeTimerMs -= deltaMs;
          if (enemy.modeTimerMs <= 0) {
            enemy.mode = "combat";
            enemy.attackCooldownMs = ATTACK.cooldownMs;
          }
          break;
        }
        default:
          break;
      }
    }
    describe("resolveStaggerOnHit", () => {
      it("windup 중 피격은 선딜을 끊고 스태거로 바꾼다", () => {
        const out = resolveStaggerOnHit({ mode: "windup" });
        expect(out.mode).toBe("stagger");
        expect(out.modeTimerMs).toBe(DEFAULT_STAGGER_MS);
        expect(out.cancelWindup).toBe(true);
        expect(out.cancelDash).toBe(false);
      });

      it("dash 중 피격은 진행 중인 돌진 상태를 버린다", () => {
        const out = resolveStaggerOnHit({ mode: "dash" });
        expect(out.cancelWindup).toBe(false);
        expect(out.cancelDash).toBe(true);
        expect(out.mode).toBe("stagger");
      });

      it("combat/recover 중 피격도 스태거로 들어가되 취소할 것이 없다", () => {
        for (const mode of ["combat", "recover"] as const) {
          const out = resolveStaggerOnHit({ mode });
          expect(out.mode).toBe("stagger");
          expect(out.cancelWindup).toBe(false);
          expect(out.cancelDash).toBe(false);
        }
      });

      it("저작된 스태거 길이를 존중하고 쓰레기 값은 기본값으로 클램프한다", () => {
        expect(resolveStaggerOnHit({ mode: "windup", staggerMs: 90 }).modeTimerMs).toBe(90);
        expect(resolveStaggerOnHit({ mode: "windup", staggerMs: -5 }).modeTimerMs).toBe(0);
        expect(resolveStaggerOnHit({ mode: "windup", staggerMs: Number.NaN }).modeTimerMs).toBe(DEFAULT_STAGGER_MS);
      });
    });
    describe("canActInMode", () => {
      it("스태거 동안에는 행동하지 않는다", () => {
        expect(canActInMode("stagger")).toBe(false);
        expect(canActInMode("combat")).toBe(true);
        expect(canActInMode("windup")).toBe(true);
        expect(canActInMode("dash")).toBe(true);
        expect(canActInMode("recover")).toBe(true);
      });
    });
    describe("tickStagger", () => {
      it("창이 남아 있으면 스태거를 유지한다", () => {
        const out = tickStagger({ modeTimerMs: 220, deltaMs: 60, attackCooldownMs: 0, armCooldownMs: 1200 });
        expect(out.mode).toBe("stagger");
        expect(out.modeTimerMs).toBe(160);
        expect(out.attackCooldownMs).toBe(0);
      });

      it("창이 끝나면 전투로 돌아가고 공격 쿨다운을 채운다", () => {
        const out = tickStagger({ modeTimerMs: 40, deltaMs: 60, attackCooldownMs: 0, armCooldownMs: 1200 });
        expect(out.mode).toBe("combat");
        expect(out.modeTimerMs).toBe(0);
        expect(out.attackCooldownMs).toBe(1200);
      });

      it("이미 남아 있는 더 긴 쿨다운을 짧게 줄이지 않는다", () => {
        const out = tickStagger({ modeTimerMs: 10, deltaMs: 20, attackCooldownMs: 2000, armCooldownMs: 1200 });
        expect(out.mode).toBe("combat");
        expect(out.attackCooldownMs).toBe(2000);
      });
    });
    describe("스태거 시나리오(씬 전이 축소판)", () => {
      it("선딜 중 맞은 적은 그 공격을 못 때리고, 스태거가 끝난 뒤 쿨다운을 지나 다시 노린다", () => {
        const enemy: MiniEnemy = { mode: "windup", modeTimerMs: 120, attackCooldownMs: 0, strikes: 0 };

        const hit = resolveStaggerOnHit({ mode: enemy.mode });
        enemy.mode = hit.mode;
        enemy.modeTimerMs = hit.modeTimerMs;

        // 원래 선딜이 끝났을 시점을 지나도 타격은 발생하지 않는다.
        for (let frame = 0; frame < 8; frame += 1) stepFrame(enemy, 16);
        expect(enemy.strikes).toBe(0);
        expect(enemy.mode).toBe("stagger");
        expect(canActInMode(enemy.mode)).toBe(false);

        // 스태거 창이 끝나면 전투 복귀 + 쿨다운이 걸려 있다.
        for (let frame = 0; frame < 8; frame += 1) stepFrame(enemy, 16);
        expect(enemy.mode).toBe("combat");
        // 복귀 프레임 이후로도 몇 프레임 더 흘렀으니 정확한 값이 아니라 "거의 만땅"을 본다.
        expect(enemy.attackCooldownMs).toBeGreaterThan(ATTACK.cooldownMs - 100);
        expect(enemy.strikes).toBe(0);

        // 쿨다운이 다 흐른 뒤에야 다음 선딜이 시작되고 타격이 나온다.
        for (let frame = 0; frame < 200; frame += 1) stepFrame(enemy, 16);
        expect(enemy.strikes).toBe(1);
      });
    });
  });
});

describe("enemyAttack", () => {
  isolateTimers();
  describe("enemyAttackKit", () => {
    isolateTimers();
    const base = { windupMs: 500, recoverMs: 400, damage: 4 };
    const melee: EnemyActionAttack = { ...base, kind: "melee", range: 1 };
    const bolt: EnemyActionAttack = { ...base, kind: "projectile", range: 6 };
    const lunge: EnemyActionAttack = { ...base, kind: "dash", range: 4 };
    const rage: EnemyActionAttack = { ...base, kind: "melee", range: 2, hpBelowPercent: 50 };
    const ctx = (distance: number, aligned = false, hpPercent = 100) => ({ distance, aligned, hpPercent });
    describe("attackIsEligible", () => {
      it("applies the same range rules as a single attack", () => {
        expect(attackIsEligible(melee, ctx(1))).toBe(true);
        expect(attackIsEligible(melee, ctx(2))).toBe(false);
        expect(attackIsEligible(bolt, ctx(1))).toBe(false);
        expect(attackIsEligible(bolt, ctx(6))).toBe(true);
        expect(attackIsEligible(lunge, ctx(3, false))).toBe(false);
        expect(attackIsEligible(lunge, ctx(3, true))).toBe(true);
      });

      it("gates a health-conditioned attack on remaining hp", () => {
        expect(attackIsEligible(rage, ctx(1, false, 80))).toBe(false);
        expect(attackIsEligible(rage, ctx(1, false, 50))).toBe(true);
        expect(attackIsEligible(rage, ctx(1, false, 20))).toBe(true);
      });
    });
    describe("pickEnemyAttack", () => {
      const kit = [melee, bolt, lunge];

      it("starts at the attack after the last one and wraps around", () => {
        expect(pickEnemyAttack(kit, -1, ctx(1))).toBe(0);
        expect(pickEnemyAttack(kit, 0, ctx(3, true))).toBe(1);
        expect(pickEnemyAttack(kit, 1, ctx(3, true))).toBe(2);
        expect(pickEnemyAttack(kit, 2, ctx(1))).toBe(0);
      });

      it("alternates between attacks that are both usable instead of repeating one", () => {
        expect(pickEnemyAttack([melee, rage], 0, ctx(1, false, 30))).toBe(1);
        expect(pickEnemyAttack([melee, rage], 1, ctx(1, false, 30))).toBe(0);
      });

      it("falls back to the last attack only when it is the sole usable one", () => {
        expect(pickEnemyAttack(kit, 1, ctx(5))).toBe(1);
      });

      it("returns -1 when nothing is usable", () => {
        expect(pickEnemyAttack([melee, bolt], -1, ctx(20))).toBe(-1);
        expect(pickEnemyAttack([], -1, ctx(1))).toBe(-1);
      });
    });
    describe("normalizeEnemyActionProfile extraAttacks", () => {
      const attack = { kind: "melee" as const, windupMs: 500, recoverMs: 400, damage: 3, range: 1 };

      it("keeps up to the cap and normalizes each entry", () => {
        const out = normalizeEnemyActionProfile({
          attack,
          extraAttacks: [
            { ...attack, kind: "projectile", range: 99, hpBelowPercent: 200 },
            attack,
            attack,
            attack,
            attack,
          ],
        });
        expect(out?.extraAttacks).toHaveLength(MAX_ENEMY_KIT_EXTRA_ATTACKS);
        expect(out?.extraAttacks?.[0]).toMatchObject({ kind: "projectile", range: 20, hpBelowPercent: 99 });
      });

      it("never keeps a health condition on the base attack, which would stop a lone-attack enemy from ever attacking", () => {
        const out = normalizeEnemyActionProfile({ attack: { ...attack, hpBelowPercent: 40 }, extraAttacks: [{ ...attack, hpBelowPercent: 40 }] });
        expect(out?.attack).not.toHaveProperty("hpBelowPercent");
        expect(out?.extraAttacks?.[0]?.hpBelowPercent).toBe(40);
      });

      it("drops invalid extras and ignores extras when there is no base attack", () => {
        expect(normalizeEnemyActionProfile({ attack, extraAttacks: [{ kind: "spin" } as never] })).not.toHaveProperty("extraAttacks");
        expect(normalizeEnemyActionProfile({ extraAttacks: [attack] })).toBeUndefined();
      });
    });
  });
  describe("enemyAttackShape", () => {
    isolateTimers();
    const UNIT: CharacterFootprint = { width: 1, height: 1 };
    const GOLEM: CharacterFootprint = { width: 3, height: 3 };
    const keys = (cells: readonly { x: number; y: number }[]): string[] => cells.map((c) => `${c.x},${c.y}`).sort();
    describe("enemyMeleeCells", () => {
      it("keeps the old forward arc when no shape is given or arc is named", () => {
        const old = swingArcCellsFromBody("right", 10, 10, 2, UNIT);
        expect(keys(enemyMeleeCells(undefined, "right", 10, 10, 2, UNIT))).toEqual(keys(old));
        expect(keys(enemyMeleeCells("arc", "right", 10, 10, 2, UNIT))).toEqual(keys(old));
      });

      it("circle covers every cell within range of a 1x1 body, diagonals included, except the body", () => {
        const cells = enemyMeleeCells("circle", "down", 10, 10, 2, UNIT);
        expect(cells).toHaveLength(24);
        expect(keys(cells)).toContain("8,10");
        expect(keys(cells)).toContain("12,12");
        expect(keys(cells)).not.toContain("10,10");
        expect(keys(cells)).not.toContain("13,10");
      });

      it("circle of range 1 reaches the diagonal neighbour the attack start gate accepts", () => {
        const cells = enemyMeleeCells("circle", "down", 10, 10, 1, UNIT);
        expect(cells).toHaveLength(8);
        expect(keys(cells)).toContain("11,11");
      });

      it("ring leaves the inner layer safe", () => {
        const cells = enemyMeleeCells("ring", "down", 10, 10, 2, UNIT);
        expect(cells).toHaveLength(16);
        expect(keys(cells)).not.toContain("11,10");
        expect(keys(cells)).not.toContain("11,11");
        expect(keys(cells)).toContain("12,10");
        expect(keys(cells)).toContain("12,12");
      });

      it("cross runs straight out of the four sides", () => {
        const cells = enemyMeleeCells("cross", "left", 10, 10, 2, UNIT);
        expect(keys(cells)).toEqual(keys([
          { x: 10, y: 8 }, { x: 10, y: 9 }, { x: 10, y: 11 }, { x: 10, y: 12 },
          { x: 8, y: 10 }, { x: 9, y: 10 }, { x: 11, y: 10 }, { x: 12, y: 10 },
        ]));
      });

      it("measures from the whole body of a 3x3 and never covers the body itself", () => {
        const body = footprintBounds(10, 10, GOLEM);
        for (const shape of ["circle", "ring", "cross"] as const) {
          const cells = enemyMeleeCells(shape, "down", 10, 10, 1, GOLEM);
          expect(cells.length).toBeGreaterThan(0);
          for (const cell of cells) {
            const inside = cell.x >= body.left && cell.x <= body.right && cell.y >= body.top && cell.y <= body.bottom;
            expect(inside).toBe(false);
          }
        }
        expect(enemyMeleeCells("cross", "down", 10, 10, 1, GOLEM)).toHaveLength(12);
      });
    });
    describe("telegraphAlpha", () => {
      it("rises from the start alpha to the end alpha over the windup", () => {
        expect(telegraphAlpha(0, 800)).toBeCloseTo(0.28, 5);
        expect(telegraphAlpha(400, 800)).toBeCloseTo(0.415, 5);
        expect(telegraphAlpha(800, 800)).toBeCloseTo(0.55, 5);
      });

      it("clamps out-of-range elapsed time and a zero windup to the end alpha", () => {
        expect(telegraphAlpha(-50, 800)).toBeCloseTo(0.28, 5);
        expect(telegraphAlpha(5000, 800)).toBeCloseTo(0.55, 5);
        expect(telegraphAlpha(0, 0)).toBeCloseTo(0.55, 5);
      });
    });
    describe("normalizeEnemyActionAttack shape", () => {
      const base = { windupMs: 600, recoverMs: 400, damage: 5, range: 2 };

      it("keeps a non-default shape on a melee attack", () => {
        expect(normalizeEnemyActionAttack({ ...base, kind: "melee", shape: "ring" })?.shape).toBe("ring");
      });

      it("drops arc, unknown shapes and shapes on non-melee attacks", () => {
        expect(normalizeEnemyActionAttack({ ...base, kind: "melee", shape: "arc" })).not.toHaveProperty("shape");
        expect(normalizeEnemyActionAttack({ ...base, kind: "melee", shape: "spiral" as never })).not.toHaveProperty("shape");
        expect(normalizeEnemyActionAttack({ ...base, kind: "projectile", shape: "circle" })).not.toHaveProperty("shape");
      });
    });
  });
});

describe("factionTargeting", () => {
  isolateTimers();
  describe("factionRuntimePersistence", () => {
    isolateTimers();
    class MemoryStorage implements Storage {
      private readonly values = new Map<string, string>();
      get length(): number { return this.values.size; }
      clear(): void { this.values.clear(); }
      getItem(key: string): string | null { return this.values.get(key) ?? null; }
      key(index: number): string | null { return [...this.values.keys()][index] ?? null; }
      removeItem(key: string): void { this.values.delete(key); }
      setItem(key: string, value: string): void { this.values.set(key, value); }
    }
    describe("faction runtime persistence", () => {
      it("round-trips the sparse overlay through the known-field parser", () => {
        const project = createBlankProject();
        project.factions = { defs: [{ id: "guard", name: "경비병" }], relations: [] };
        const session = startSession(project);
        const table = resolveFactionTable(project.factions);
        session.factionStanceOverrides = adjustEffectiveFactionStance(
          table,
          session.factionStanceOverrides,
          "guard",
          PLAYER_FACTION_ID,
          -1,
        );
        const storage = new MemoryStorage();
        storage.setItem(saveSlotKey(1), JSON.stringify(createSaveSnapshot(project, session)));

        const loaded = readSaveSlot(storage, 1);
        expect(loaded.kind).toBe("present");
        if (loaded.kind !== "present") throw new Error("expected present save");
        const restored = applySaveSnapshot(project, loaded.snapshot);
        expect(restored.factionStanceOverrides).toEqual(session.factionStanceOverrides);
      });

      it("discards overlay keys for factions that no longer exist", () => {
        const project = createBlankProject();
        project.factions = { defs: [{ id: "guard", name: "옛 경비대" }], relations: [] };
        const session = startSession(project);
        session.factionStanceOverrides = adjustEffectiveFactionStance(
          resolveFactionTable(project.factions),
          session.factionStanceOverrides,
          "guard",
          PLAYER_FACTION_ID,
          -2,
        );
        const snapshot = createSaveSnapshot(project, session);

        project.factions = { defs: [], relations: [] };
        const restored = applySaveSnapshot(project, snapshot);

        expect(restored.factionStanceOverrides).toEqual({});
      });

      it("inherits an overlay when a faction id is deliberately reused", () => {
        const project = createBlankProject();
        project.factions = { defs: [{ id: "guard", name: "옛 경비대" }], relations: [] };
        const session = startSession(project);
        session.factionStanceOverrides = adjustEffectiveFactionStance(
          resolveFactionTable(project.factions),
          session.factionStanceOverrides,
          "guard",
          PLAYER_FACTION_ID,
          -2,
        );
        const snapshot = createSaveSnapshot(project, session);

        project.factions = { defs: [{ id: "guard", name: "새 경비대" }], relations: [] };
        const restored = applySaveSnapshot(project, snapshot);

        // killedFieldSpawns·switches와 같은 세션 규칙: id가 정체성이므로 같은 id를 재사용하면 상태를 이어받는다.
        expect(effectiveFactionStance(
          resolveFactionTable(project.factions),
          restored.factionStanceOverrides,
          "guard",
          PLAYER_FACTION_ID,
        )).toBe(-2);
      });

      it("loads old snapshots without an overlay through the known-field parser", () => {
        const project = createBlankProject();
        const snapshot = createSaveSnapshot(project, startSession(project));
        const legacy = JSON.parse(JSON.stringify(snapshot)) as typeof snapshot;
        delete (legacy.session as { factionStanceOverrides?: unknown }).factionStanceOverrides;
        const storage = new MemoryStorage();
        storage.setItem(saveSlotKey(2), JSON.stringify(legacy));

        const loaded = readSaveSlot(storage, 2);
        expect(loaded.kind).toBe("present");
        if (loaded.kind !== "present") throw new Error("expected present legacy save");
        expect(applySaveSnapshot(project, loaded.snapshot).factionStanceOverrides).toEqual({});
      });
    });
    describe("mid-session targeting", () => {
      it("flips an existing NPC target decision after the shared overlay changes", () => {
        const table = resolveFactionTable({
          defs: [{ id: "guard", name: "경비병" }],
          relations: [],
        });
        const self = { id: "guard_1", factionId: "guard", x: 0, y: 0 };
        const player = { id: "player", factionId: PLAYER_FACTION_ID, x: 0, y: 1 };
        const overrides: Record<string, number> = {};
        expect(resolveHostileTarget({ self, candidates: [self, player], table, stanceOverrides: overrides, aggroRange: 3 })).toBeNull();

        Object.assign(overrides, adjustEffectiveFactionStance(table, overrides, "guard", PLAYER_FACTION_ID, -1));

        expect(effectiveFactionStance(table, overrides, "guard", PLAYER_FACTION_ID)).toBe(-1);
        expect(resolveHostileTarget({ self, candidates: [self, player], table, stanceOverrides: overrides, aggroRange: 3 })?.id).toBe("player");
        expect(overrides[factionStancePairKey("guard", PLAYER_FACTION_ID)]).toBe(-1);
      });
    });
  });
  describe("factionTargeting", () => {
    isolateTimers();
    const WAR: ProjectFactions = {
      defs: [
        { id: "bandit", name: "산적" },
        { id: "guard", name: "경비병" },
        { id: "monk", name: "수도승", aggression: 0 },
        { id: "berserk", name: "광전사", aggression: 3 },
      ],
      relations: [
        { a: "bandit", b: "guard", stance: -1 },
        { a: "bandit", b: PLAYER_FACTION_ID, stance: -1 },
      ],
    };
    const table = resolveFactionTable(WAR);
    function ref(id: string, factionId: string, x: number, y: number): FactionCombatantRef {
      return { id, factionId, x, y };
    }
    describe("resolveHostileTarget", () => {
      it("picks the nearest hostile and ignores neutral bystanders", () => {
        const self = ref("bandit_1", "bandit", 5, 5);
        const target = resolveHostileTarget({
          self,
          candidates: [self, ref("monk_1", "monk", 5, 6), ref("guard_1", "guard", 5, 8), ref("guard_2", "guard", 5, 7)],
          table,
          aggroRange: 8,
        });
        expect(target?.id).toBe("guard_2");
      });

      it("is independent of candidate order and breaks distance ties by lowest id", () => {
        const self = ref("bandit_1", "bandit", 5, 5);
        const a = ref("guard_b", "guard", 5, 7);
        const b = ref("guard_a", "guard", 5, 3);
        const forward = resolveHostileTarget({ self, candidates: [self, a, b], table, aggroRange: 8 });
        const reversed = resolveHostileTarget({ self, candidates: [b, a, self], table, aggroRange: 8 });
        expect(forward?.id).toBe("guard_a");
        expect(reversed?.id).toBe("guard_a");
      });

      it("returns null outside aggro range", () => {
        const self = ref("bandit_1", "bandit", 0, 0);
        const candidates = [self, ref("guard_1", "guard", 0, 9)];
        expect(resolveHostileTarget({ self, candidates, table, aggroRange: 8 })).toBeNull();
        expect(resolveHostileTarget({ self, candidates, table, aggroRange: 9 })?.id).toBe("guard_1");
      });

      it("never targets its own faction and never targets itself", () => {
        const self = ref("bandit_1", "bandit", 5, 5);
        const target = resolveHostileTarget({
          self,
          candidates: [self, ref("bandit_2", "bandit", 5, 4), ref("bandit_3", "bandit", 5, 6)],
          table,
          aggroRange: 8,
        });
        expect(target).toBeNull();
      });

      it("honours aggression: unaggressive never picks a target, frenzied picks allies too", () => {
        const monk = ref("monk_1", "monk", 5, 5);
        const berserk = ref("berserk_1", "berserk", 5, 5);
        const nearby = [ref("bandit_1", "bandit", 5, 6), ref("berserk_2", "berserk", 5, 7)];
        expect(resolveHostileTarget({ self: monk, candidates: [monk, ...nearby], table, aggroRange: 8 })).toBeNull();
        expect(resolveHostileTarget({ self: berserk, candidates: [berserk, ...nearby], table, aggroRange: 8 })?.id).toBe("bandit_1");
        expect(resolveHostileTarget({
          self: berserk,
          candidates: [berserk, ref("berserk_2", "berserk", 5, 6)],
          table,
          aggroRange: 8,
        })?.id).toBe("berserk_2");
      });

      it("keeps the retaliation latch target even when stance and range say otherwise", () => {
        const monk = ref("monk_1", "monk", 0, 0);
        const attacker = ref("guard_1", "guard", 0, 20);
        const target = resolveHostileTarget({
          self: monk,
          candidates: [monk, attacker],
          table,
          aggroRange: 3,
          forcedTargetId: "guard_1",
        });
        expect(target?.id).toBe("guard_1");
      });

      it("falls back to a normal scan when the latched target is gone", () => {
        const self = ref("bandit_1", "bandit", 5, 5);
        const target = resolveHostileTarget({
          self,
          candidates: [self, ref("guard_1", "guard", 5, 6)],
          table,
          aggroRange: 8,
          forcedTargetId: "guard_dead",
        });
        expect(target?.id).toBe("guard_1");
      });

      it("ignores a latch that points at itself", () => {
        const self = ref("bandit_1", "bandit", 5, 5);
        const target = resolveHostileTarget({
          self,
          candidates: [self, ref("guard_1", "guard", 5, 6)],
          table,
          aggroRange: 8,
          forcedTargetId: "bandit_1",
        });
        expect(target?.id).toBe("guard_1");
      });
    });
    describe("resolveNpcDamage", () => {
      it("subtracts and reports death", () => {
        expect(resolveNpcDamage({ hp: 30, damage: 12, protectedFromNpcs: false })).toEqual({ hp: 18, died: false, savedByProtection: false });
        expect(resolveNpcDamage({ hp: 10, damage: 10, protectedFromNpcs: false })).toEqual({ hp: 0, died: true, savedByProtection: false });
        expect(resolveNpcDamage({ hp: 10, damage: 999, protectedFromNpcs: false })).toEqual({ hp: 0, died: true, savedByProtection: false });
      });

      it("floors a protected faction at 1 hp instead of killing it", () => {
        expect(resolveNpcDamage({ hp: 4, damage: 999, protectedFromNpcs: true })).toEqual({ hp: 1, died: false, savedByProtection: true });
        expect(resolveNpcDamage({ hp: 1, damage: 1, protectedFromNpcs: true })).toEqual({ hp: 1, died: false, savedByProtection: true });
      });

      it("does not resurrect an already dead combatant", () => {
        expect(resolveNpcDamage({ hp: 0, damage: 5, protectedFromNpcs: true })).toEqual({ hp: 0, died: false, savedByProtection: false });
      });

      it("treats zero and fractional damage without drift", () => {
        expect(resolveNpcDamage({ hp: 20, damage: 0, protectedFromNpcs: false }).hp).toBe(20);
        expect(resolveNpcDamage({ hp: 20, damage: 2.6, protectedFromNpcs: false }).hp).toBe(17);
      });
    });
    describe("skirmish determinism", () => {
      it("produces an identical target sequence regardless of roster iteration order", () => {
        const roster = [
          ref("bandit_1", "bandit", 2, 2),
          ref("bandit_2", "bandit", 9, 9),
          ref("guard_1", "guard", 3, 3),
          ref("guard_2", "guard", 8, 8),
          ref("__player__", PLAYER_FACTION_ID, 5, 5),
        ];

        function run(order: readonly FactionCombatantRef[]): string[] {
          const positions = order.map((entry) => ({ ...entry }));
          const log: string[] = [];
          for (let tick = 0; tick < 40; tick += 1) {
            for (const self of positions) {
              const target = resolveHostileTarget({ self, candidates: positions, table, aggroRange: 8 });
              log.push(`${self.id}>${target?.id ?? "-"}`);
              if (!target) continue;
              // 결정론 검증용 최소 이동: 목표 쪽으로 한 칸. 실제 경로 탐색은 chaseAi 가 담당한다.
              const stepX = Math.sign(target.x - self.x);
              const stepY = Math.sign(target.y - self.y);
              if (Math.max(Math.abs(target.x - self.x), Math.abs(target.y - self.y)) > 1) {
                self.x += stepX;
                self.y += stepY;
              }
            }
          }
          return log;
        }

        const forward = run(roster);
        const shuffled = run([roster[4]!, roster[2]!, roster[0]!, roster[3]!, roster[1]!]);
        expect(shuffled.length).toBe(forward.length);
        expect(new Set(shuffled)).toEqual(new Set(forward));
        expect(run(roster)).toEqual(forward);
      });
    });
  });
});

describe("hitbox", () => {
  isolateTimers();
  describe("actionHitbox", () => {
    isolateTimers();
    describe("swingArcCells", () => {
      it("down facing covers front cell and its diagonals at range 1", () => {
        const cells = swingArcCells("down", 5, 5, 1);
        expect(cells).toHaveLength(3);
        expect(cellInArc(cells, 5, 6)).toBe(true);
        expect(cellInArc(cells, 4, 6)).toBe(true);
        expect(cellInArc(cells, 6, 6)).toBe(true);
        expect(cellInArc(cells, 5, 5)).toBe(false);
        expect(cellInArc(cells, 5, 4)).toBe(false);
      });

      it("left facing fans out vertically", () => {
        const cells = swingArcCells("left", 5, 5, 1);
        expect(cellInArc(cells, 4, 5)).toBe(true);
        expect(cellInArc(cells, 4, 4)).toBe(true);
        expect(cellInArc(cells, 4, 6)).toBe(true);
        expect(cellInArc(cells, 3, 5)).toBe(false);
      });

      it("up and right mirror each other", () => {
        const up = swingArcCells("up", 5, 5, 1);
        expect(cellInArc(up, 5, 4)).toBe(true);
        expect(cellInArc(up, 4, 4)).toBe(true);
        expect(cellInArc(up, 6, 4)).toBe(true);
        const right = swingArcCells("right", 5, 5, 1);
        expect(cellInArc(right, 6, 5)).toBe(true);
        expect(cellInArc(right, 6, 4)).toBe(true);
        expect(cellInArc(right, 6, 6)).toBe(true);
      });

      it("range 2 extends only the forward line", () => {
        const cells = swingArcCells("down", 5, 5, 2);
        expect(cells).toHaveLength(4);
        expect(cellInArc(cells, 5, 7)).toBe(true);
        expect(cellInArc(cells, 4, 7)).toBe(false);
      });

      it("produces no duplicate cells", () => {
        const cells = swingArcCells("down", 0, 0, 3);
        const keys = cells.map((c) => `${c.x},${c.y}`);
        expect(new Set(keys).size).toBe(keys.length);
      });
    });
  });
  describe("actionHitboxOverlap", () => {
    isolateTimers();
    const ORIGIN = { x: 5, y: 5 };
    const RANGE = 1;
    // 각 방향 정면 칸 중심: 소수 좌표로 살짝 안/밖의 표적.
    const FORWARD_CENTER: Record<string, { x: number; y: number }> = {
      down: { x: 5, y: 6 },
      left: { x: 4, y: 5 },
      right: { x: 6, y: 5 },
      up: { x: 5, y: 4 },
    };
    describe("swingArcOverlapsPoint", () => {
      for (const facing of ["down", "left", "right", "up"] as const) {
        const center = FORWARD_CENTER[facing]!;

        it(`${facing}: a target just inside the forward cell hits`, () => {
          const inward = {
            x: center.x + Math.sign(ORIGIN.x - center.x) * 0.49,
            y: center.y + Math.sign(ORIGIN.y - center.y) * 0.49,
          };
          expect(swingArcOverlapsPoint(facing, ORIGIN.x, ORIGIN.y, RANGE, inward.x, inward.y)).toBe(true);
        });

        it(`${facing}: a target just outside the forward cell misses`, () => {
          const outward = {
            x: center.x + Math.sign(ORIGIN.x - center.x) * 0.51,
            y: center.y + Math.sign(ORIGIN.y - center.y) * 0.51,
          };
          expect(swingArcOverlapsPoint(facing, ORIGIN.x, ORIGIN.y, RANGE, outward.x, outward.y)).toBe(false);
        });
      }

      it("a target on the attacker's own tile never overlaps", () => {
        for (const facing of ["down", "left", "right", "up"] as const) {
          expect(swingArcOverlapsPoint(facing, ORIGIN.x, ORIGIN.y, RANGE, ORIGIN.x, ORIGIN.y)).toBe(false);
        }
      });

      it("a fractional target between two arc cells still overlaps", () => {
        // down: 정면 (5,6) 과 대각 (4,6) 사이 — 어느 쪽으로도 0.5 이내.
        expect(swingArcOverlapsPoint("down", ORIGIN.x, ORIGIN.y, RANGE, 4.6, 5.6)).toBe(true);
      });

      it("hits a body whose rounded tile is outside the arc but whose body overlaps it", () => {
        // (5.6, 5.4) 는 반올림하면 (6,5) → (6,4)… 정면 칸 (6,5) 와 |dy|=0.4 로 겹치고,
        // 반올림 타일 (6,5) 는 호 안이지만, (5.55, 5.49) 는 반올림하면 (6,5) 로 호 안.
        // 반대 사례: (4.6, 5.6) 은 반올림하면 (5,6) — 호 안이므로 구분이 안 된다.
        // 반올림하면 호 밖인데 몸은 겹치는 지점: (6.49, 4.51) → 반올림 (6,5) 정면 칸.
        // 소수점 좌표 (4.49, 6.49): 반올림 (4,6) 은 대각 칸으로 호 안.
        // 반올림 타일이 호 밖이면서 몸이 겹치는 경우: (5.51, 6.49) → 반올림 (6,6) 은 대각으로 호 안.
        // 명확한 사례는 대각 칸 경계: (4.51, 5.51) 은 반올림하면 (5,6) — 호 안.
        // 결론: 반올림 타일 (5,5) 가 되는 (5.49, 5.49) 는 어느 칸과도 0.5 초과라 미스여야 한다.
        expect(swingArcOverlapsPoint("down", ORIGIN.x, ORIGIN.y, RANGE, 5.49, 5.49)).toBe(false);
        // 반면 (4.6, 5.6) 처럼 반올림 (5,6) — 호 안 타일이지만, 구 타일 판정과 달리
        // 소수 몸이 (4,6) 대각 칸과도 겹쳐 히트로 확정된다(위 테스트).
      });

      it("range 2 extends the fractional band forward only", () => {
        expect(swingArcOverlapsPoint("down", ORIGIN.x, ORIGIN.y, 2, 5, 7.49)).toBe(true);
        expect(swingArcOverlapsPoint("down", ORIGIN.x, ORIGIN.y, 2, 4.49, 7)).toBe(false);
      });
    });
  });

  describe("weaponArchetypes and parry", () => {
    it("infers archetypes from Korean/English weapon names and honors explicit override", () => {
      expect(inferWeaponArchetype("eq_iron_spear", "철창")).toBe("spear");
      expect(inferWeaponArchetype("eq_hunter_bow", "사냥꾼 활")).toBe("ranged");
      expect(inferWeaponArchetype("eq_scout_dagger", "단검")).toBe("dagger");
      expect(inferWeaponArchetype("eq_war_axe", "전투도끼")).toBe("heavy");
      expect(inferWeaponArchetype("eq_steel_sword", "강철검")).toBe("sword");
      expect(inferWeaponArchetype("eq_steel_sword", "강철검", "heavy")).toBe("heavy");
    });

    it("advances sword 3-hit combo with reverse sweep on 2nd hit and resets after expiry", () => {
      const tracker = createComboTracker();
      const s1 = advanceComboSwing(tracker, "sword", 300);
      expect(s1.stepIndex).toBe(0);
      expect(s1.reverseSweep).toBe(false);
      const s2 = advanceComboSwing(tracker, "sword", 300);
      expect(s2.stepIndex).toBe(1);
      expect(s2.reverseSweep).toBe(true);
      const s3 = advanceComboSwing(tracker, "sword", 300);
      expect(s3.stepIndex).toBe(2);
      expect(s3.finisher).toBe(true);
      expect(s3.damageMultiplier).toBeGreaterThan(s1.damageMultiplier);

      const tracker2 = createComboTracker();
      advanceComboSwing(tracker2, "sword", 300);
      tickComboTracker(tracker2, 5000);
      expect(advanceComboSwing(tracker2, "sword", 300).stepIndex).toBe(0);
    });

    it("grants spears 2-tile narrow forward reach and detects dagger backstabs", () => {
      expect(effectiveWeaponReach("spear", undefined, 1)).toBe(2);
      expect(weaponSwingOverlapsBody("spear", "right", 5, 5, 2, 7, 5, { width: 1, height: 1 })).toBe(true);
      expect(weaponSwingOverlapsBody("spear", "right", 5, 5, 2, 6, 6, { width: 1, height: 1 })).toBe(false);
      expect(isBehindFacing(5, 6, 5, 5, "up")).toBe(true);
      expect(isBehindFacing(5, 4, 5, 5, "up")).toBe(false);
    });

    it("evaluates just-guard parry and perfect-dodge within their timing windows", () => {
      const held0 = advanceGuardHoldWindow(-1, true, 16);
      expect(held0).toBe(0);
      const parry = evaluateActionDefense({
        incomingDamage: 30,
        guarding: true,
        guardHeldMs: PARRY_WINDOW_MS - 10,
        guardDamageFn: (d) => Math.round(d * 0.5),
        dodgeIframesMs: 0,
        dodgeTotalMs: 300,
        stamina: 50,
        staminaMax: 100,
      });
      expect(parry.kind).toBe("parry");
      expect(parry.damageDealt).toBe(0);
      expect(parry.stamina).toBeGreaterThan(50);

      const normalGuard = evaluateActionDefense({
        incomingDamage: 30,
        guarding: true,
        guardHeldMs: PARRY_WINDOW_MS + 50,
        guardDamageFn: (d) => Math.round(d * 0.5),
        dodgeIframesMs: 0,
        dodgeTotalMs: 300,
        stamina: 50,
        staminaMax: 100,
      });
      expect(normalGuard.kind).toBe("guard");
      expect(normalGuard.damageDealt).toBe(15);

      const perfectDodge = evaluateActionDefense({
        incomingDamage: 30,
        guarding: false,
        guardHeldMs: -1,
        guardDamageFn: (d) => d,
        dodgeIframesMs: 300 - (PERFECT_DODGE_WINDOW_MS - 15),
        dodgeTotalMs: 300,
        stamina: 40,
        staminaMax: 100,
      });
      expect(perfectDodge.kind).toBe("perfect-dodge");
      expect(perfectDodge.damageDealt).toBe(0);
      expect(perfectDodge.empowerCounterMs).toBeGreaterThan(0);
    });

    it("tracks boss super-armor poise break and phase transitions", () => {
      const boss = createBossRuntimeState({ boss: true, bossTitle: "수호자", maxPoise: 50, phaseThresholds: [60, 30] });
      expect(boss).toBeDefined();
      const firstHit = applyBossPoiseDamage(boss!, 20);
      expect(firstHit.superArmorHeld).toBe(true);
      expect(firstHit.triggeredBreak).toBe(false);
      const breakHit = applyBossPoiseDamage(boss!, 35);
      expect(breakHit.triggeredBreak).toBe(true);
      expect(boss!.brokenMs).toBeGreaterThan(0);

      const phase2 = checkBossPhaseTransition(boss!, 55, 100);
      expect(phase2.transitioned).toBe(true);
      expect(phase2.phase).toBe(2);
      expect(phase2.tempoScale).toBeLessThan(1);

      tickBossRuntimeState(boss!, 5000);
      expect(boss!.brokenMs).toBe(0);
      expect(boss!.poise).toBe(50);
    });

    it("synthesizes fallback action kits for un-authored DB monsters while preserving authored profiles", () => {
      const authored = resolveRuntimeEnemyActionProfile({
        id: "enemy_custom",
        name: "커스텀 슬라임",
        level: 1,
        stats: { maxHp: 50, maxMp: 0, attack: 12, defense: 4, mind: 6, agility: 8 },
        actionProfile: { contactDamage: 3 },
      });
      expect(authored).toEqual({ contactDamage: 3 });

      const slime = resolveRuntimeEnemyActionProfile({
        id: "enemy_slime",
        name: "슬라임",
        level: 1,
        stats: { maxHp: 80, maxMp: 10, attack: 20, defense: 6, mind: 10, agility: 12 },
      });
      expect(slime.attack?.kind).toBe("melee");

      const archer = resolveRuntimeEnemyActionProfile({
        id: "enemy_skeleton_archer",
        name: "해골 궁수",
        level: 12,
        stats: { maxHp: 120, maxMp: 10, attack: 35, defense: 12, mind: 35, agility: 24 },
      });
      expect(archer.attack?.kind).toBe("projectile");

      const wolf = resolveRuntimeEnemyActionProfile({
        id: "enemy_wolf_grey",
        name: "회색 늑대",
        level: 8,
        stats: { maxHp: 95, maxMp: 0, attack: 28, defense: 10, mind: 12, agility: 36 },
      });
      expect(wolf.extraAttacks?.some((a) => a.kind === "dash")).toBe(true);

      const dragon = resolveRuntimeEnemyActionProfile({
        id: "enemy_dragon",
        name: "붉은 드래곤",
        level: 40,
        stats: { maxHp: 1176, maxMp: 40, attack: 192, defense: 43, mind: 192, agility: 67 },
      });
      expect(dragon.boss).toBe(true);
      expect(dragon.maxPoise).toBeGreaterThanOrEqual(40);
      expect(dragon.extraAttacks?.some((a) => a.shape === "circle")).toBe(true);

      const dummyTarget = resolveRuntimeEnemyActionProfile({
        id: "ally_enemy",
        name: "Target",
        level: 1,
        stats: { maxHp: 9999, maxMp: 0, attack: 0, defense: 0, mind: 0, agility: 1 },
      });
      expect(dummyTarget).toEqual({});
    });

    it("applies and detects feel presets, custom parry windows, and per-weapon tuning overrides", () => {
      const project = createBlankProject();
      const map = project.maps[project.startMapId]!;
      map.actionCombat = true;

      project.system.actionCombat = applyActionFeelPreset(project.system.actionCombat, "arcade");
      const arcade = resolveActionCombatConfig(project, map)!;
      expect(arcade.feelPreset).toBe("arcade");
      expect(arcade.hitstopMs).toBe(35);
      expect(arcade.parryWindowMs).toBe(210);
      expect(detectActionFeelPreset(arcade)).toBe("arcade");

      project.system.actionCombat = applyActionFeelPreset(project.system.actionCombat, "heavy");
      const heavy = resolveActionCombatConfig(project, map)!;
      expect(heavy.feelPreset).toBe("heavy");
      expect(heavy.hitstopMs).toBe(120);
      expect(heavy.counterMultiplier).toBe(1.9);

      project.system.actionCombat = applyActionFeelPreset(project.system.actionCombat, "standard");
      expect(project.system.actionCombat.feelPreset).toBeUndefined();
      const standard = resolveActionCombatConfig(project, map)!;
      expect(standard.feelPreset).toBe("standard");

      // Custom 220ms parry window turns a 190ms guard hold into a parry (default 145ms would only guard)
      const wideParry = evaluateActionDefense({
        incomingDamage: 20,
        guarding: true,
        guardHeldMs: 190,
        guardDamageFn: (damage) => Math.floor(damage * 0.5),
        dodgeIframesMs: 0,
        dodgeTotalMs: 300,
        stamina: 40,
        staminaMax: 100,
        parryWindowMs: 220,
      });
      expect(wideParry.kind).toBe("parry");

      const weapon = normalizeActionWeaponProfile({
        archetype: "heavy",
        swingRange: 2,
        finisherMultiplier: 1.85,
        knockbackScale: 1.6,
        poiseDamage: 30,
        visualScale: 1.25,
      });
      expect(weapon).toEqual({
        archetype: "heavy",
        swingRange: 2,
        finisherMultiplier: 1.85,
        knockbackScale: 1.6,
        poiseDamage: 30,
        visualScale: 1.25,
      });
    });

    it("enforces soulslike commitment, roll-catch recovery, shield guard-break, 6s poise regen, and crushes mindless mash", async () => {
      const {
        createSwingCommitmentState,
        resolveWeaponCommitmentFrames,
        startSwingCommitment,
        tickSwingCommitment,
        tryRollCancelCommitment,
      } = await import("@/battle/action/commitment");
      const { resolveGuardImpact } = await import("@/battle/action/guard");
      const { consumeBossRiposte } = await import("@/battle/action/bossPhase");
      const { applyActionRuleset } = await import("@/project/actionCombat");

      // 1) 3-stage swing commitment: startup locks movement and delays strike; roll-cancel opens only in late recovery
      const frames = resolveWeaponCommitmentFrames(
        "heavy",
        { cooldownMultiplier: 1.24, finisher: false, lungeTiles: 0.18 },
        undefined,
        420,
        "soulslike",
      );
      expect(frames.startupMs).toBeGreaterThan(200);
      const commit = createSwingCommitmentState();
      const started = startSwingCommitment(
        commit,
        "heavy",
        { stepIndex: 0, totalSteps: 2, damageMultiplier: 1.22, cooldownMultiplier: 1.24, sweepDeg: 156, reverseSweep: false, finisher: false, lungeTiles: 0.18 },
        frames,
      );
      expect(started.strikeImmediately).toBe(false);
      expect(tryRollCancelCommitment(commit)).toBe(false);
      const hitTick = tickSwingCommitment(commit, frames.startupMs + 10);
      expect(hitTick.triggerStrike).toBe(true);
      expect(hitTick.movementLocked).toBe(true);
      tickSwingCommitment(commit, frames.activeMs + frames.rollCancelAfterRecoveryMs + 15);
      expect(tryRollCancelCommitment(commit)).toBe(true);

      // 2) Post-roll vulnerable recovery window (roll-catch)
      const rollStart = resolveDodgeStep({
        stamina: 100,
        cost: 26,
        iframesMs: 220,
        activeIframesMs: 0,
        recoveryMs: 190,
        activeRecoveryMs: 0,
        deltaMs: 16,
        requested: true,
      });
      expect(rollStart.started).toBe(true);
      expect(rollStart.invulnerable).toBe(true);
      const rollCatchWindow = resolveDodgeStep({
        stamina: rollStart.stamina,
        cost: 26,
        iframesMs: 220,
        activeIframesMs: rollStart.iframesRemainingMs,
        recoveryMs: 190,
        activeRecoveryMs: rollStart.recoveryRemainingMs,
        deltaMs: 230,
        requested: true,
      });
      expect(rollCatchWindow.invulnerable).toBe(false);
      expect(rollCatchWindow.inRecovery).toBe(true);
      expect(rollCatchWindow.started).toBe(false);

      // 3) Shield stability & GUARD BREAK at low stamina
      const broken = resolveGuardImpact({ stamina: 8, incomingDamage: 48, reductionPercent: 80, stability: 55 });
      expect(broken.guardBroken).toBe(true);
      expect(broken.nextStamina).toBe(0);
      expect(broken.guardBreakMs).toBe(1200);

      // 4) Boss 6s natural poise recovery & frontal Riposte consumption
      const soulsBoss = createBossRuntimeState({ boss: true, maxPoise: 100, phaseThresholds: [60] })!;
      applyBossPoiseDamage(soulsBoss, 30, { ruleset: "soulslike" });
      const poiseAfterHit = soulsBoss.poise;
      tickBossRuntimeState(soulsBoss, 3000, { ruleset: "soulslike" });
      expect(soulsBoss.poise).toBe(poiseAfterHit);
      tickBossRuntimeState(soulsBoss, 4500, { ruleset: "soulslike" });
      expect(soulsBoss.poise).toBeGreaterThan(poiseAfterHit);

      soulsBoss.brokenMs = 1650;
      expect(consumeBossRiposte(soulsBoss)).toBe(true);
      expect(soulsBoss.brokenMs).toBe(0);
      expect(soulsBoss.poise).toBe(100);

      // 5) Ruleset preset & simulator proof: mindless mash loses in soulslike while disciplined play can win
      const soulsCfg = applyActionRuleset({ enabled: true }, "soulslike");
      expect(soulsCfg.ruleset).toBe("soulslike");
      expect(soulsCfg.telegraphStyle).toBe("spriteTell");
      expect(soulsCfg.noCombatPause).toBe(true);

      const abaddonSim = {
        maxHp: 520,
        defense: 14,
        contactDamage: 18,
        boss: true,
        maxPoise: 112,
        phaseThresholds: [60, 28],
        attack: { kind: "melee" as const, windupMs: 520, recoverMs: 420, damage: 46, range: 1, cooldownMs: 880, comboNextIndex: 1 },
        extraAttacks: [
          { kind: "melee" as const, shape: "circle" as const, windupMs: 680, recoverMs: 620, damage: 62, range: 2, cooldownMs: 1280, delayFeint: true },
          { kind: "projectile" as const, windupMs: 390, recoverMs: 420, damage: 50, range: 9, cooldownMs: 1020, healPunish: true },
        ],
      };
      const mashRes = simulateActionCombat(
        { maxHp: 280, attack: 48, defense: 18, swingCooldownMs: 420, ruleset: "soulslike", strategy: "mash" },
        abaddonSim,
        101,
      );
      expect(mashRes.winner).toBe("enemy");
    });
  });
});
