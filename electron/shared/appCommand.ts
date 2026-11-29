// Windows 마우스 옆 단추는 WM_APPCOMMAND 로 올라오고, Electron 은 그것을
// BrowserWindow 의 `app-command` 로 넘긴다. 명령 이름의 APPCOMMAND_ 접두와
// 밑줄은 빠지고 하이픈이 된다(APPCOMMAND_BROWSER_BACKWARD → browser-backward).
// 프로젝트가 열린 편집기 창에서는 이 기본 동작(히스토리 뒤로/앞으로)을 막는다.
// 시작 화면은 같은 단추로 칸을 오가므로 막지 않는다.

export const APP_COMMAND_BROWSER_BACKWARD = "browser-backward";
export const APP_COMMAND_BROWSER_FORWARD = "browser-forward";

export function shouldBlockBrowserAppCommand(command: string, projectOpen: boolean): boolean {
  if (!projectOpen) return false;
  return command === APP_COMMAND_BROWSER_BACKWARD || command === APP_COMMAND_BROWSER_FORWARD;
}
