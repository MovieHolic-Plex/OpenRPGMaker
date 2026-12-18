import type { CommandKind } from "@/project/commandKindRegistry";
import type { CommandContext } from "@/project/commandGuaranteeRegistry";
import type { Command, GameEvent, Project } from "@/project/types";
import { presentItemBranchLists } from "@/project/eventCommands/presentItemBranches";
import { troopAfterBattleLists } from "@/project/troopAfterBattle";

export type AuthoredCommandIndex = Readonly<Record<CommandContext, ReadonlySet<CommandKind>>>;

/**
 * Index only command trees that are committed into the canonical project model.
 * Editor drafts use their persisted original; new uncommitted events contribute nothing.
 */
export function indexAuthoredCommands(project: Project): AuthoredCommandIndex {
  const map = new Set<CommandKind>();
  const common = new Set<CommandKind>();
  const troop = new Set<CommandKind>();

  for (const gameMap of Object.values(project.maps)) {
    for (const event of gameMap.events) visitEvent(event, map);
  }
  for (const commonEvent of project.commonEvents) visitCommands(commonEvent.commands, common);
  for (const troopRecord of project.database.troops) {
    for (const page of troopRecord.battleEventPages) visitCommands(page.commands, troop);
    // 전투 뒤 이벤트는 필드에서 도는 맵 문맥 명령이다.
    for (const list of troopAfterBattleLists(troopRecord)) visitCommands(list.commands, map);
  }

  return { map, common, troop };
}

function visitEvent(event: GameEvent, found: Set<CommandKind>): void {
  if (event.draft?.kind === "new") return;
  const committed = event.draft?.kind === "edit" && event.draft.original
    ? event.draft.original
    : event;
  visitCommands(committed.commands, found);
  for (const page of committed.pages ?? []) visitCommands(page.commands, found);
}

function visitCommands(commands: readonly Command[], found: Set<CommandKind>): void {
  for (const command of commands) {
    found.add(command.kind);
    for (const branch of nestedCommandLists(command)) visitCommands(branch, found);
  }
}

export function nestedCommandLists(command: Command): readonly (readonly Command[])[] {
  switch (command.kind) {
    case "choices":
      return [
        ...command.options.map((option) => option.branch),
        ...(command.cancelBranch ? [command.cancelBranch] : []),
      ];
    case "presentItem":
      return presentItemBranchLists(command);
    case "fork":
      return [command.then, ...(command.else ? [command.else] : [])];
    case "chance":
      return command.branches.map((branch) => branch.then);
    case "loop":
      return [command.body];
    case "battleProcessing":
      return [command.victoryBranch, command.defeatBranch, command.escapeBranch].filter(isCommandList);
    case "tacticsBattle":
      return [command.victoryBranch, command.defeatBranch].filter(isCommandList);
    case "promoteActor":
    case "evolveMonster":
      return [command.successBranch, command.failureBranch].filter(isCommandList);
    case "shop":
      return [command.transactionBranch, command.failedTransactionBranch].filter(isCommandList);
    case "inn":
      return [command.stayedBranch, command.cancelledBranch, command.notEnoughBranch].filter(isCommandList);
    default:
      return [];
  }
}

function isCommandList(value: Command[] | undefined): value is Command[] {
  return value !== undefined;
}
