; OPRN Studio custom NSIS hooks (electron-builder `nsis.include`).
;
; 목표:
;   1. 손상된 설치(Uninstall exe 누락·손상·비정상 종료, 잠긴 파일, 읽기 전용 속성)에서도
;      재설치·복구·제거가 막히지 않게 한다.
;   2. 앱 본체 외의 잔여 프로세스(ELECTRON_RUN_AS_NODE AI 워커·MCP 서버·에이전트 CLI)까지 정리한다.
;   3. 제거 시 `oprn://` 프로토콜 핸들러와 대용량 업데이터 캐시(`%LOCALAPPDATA%\oprn-updater`)를
;      깔끔하게 비우고, 사용자가 원하면 설정·캐시·에이전트까지 완전 삭제할 수 있게 한다.
;      (단, 자동 업데이트 `--updated` 경로는 기존처럼 완전 무음·데이터 유지로 동작한다.)
;   4. `OPRN.Studio-Setup.exe --uninstall` (완전 삭제: `--uninstall --purge` / `/UNINSTALL --purge`) 로
;      설치기 자체에서 복구 제거를 수행할 수 있어, 설치 폴더 안의 `Uninstall OPRN Studio.exe` 가 깨져도 바로 삭제된다.
;   5. 사용자 프로젝트 폴더(`문서\OPRN Games`) 및 그 상위 폴더는 어떤 경우에도 절대 건드리지 않는다.

!macro OPRN_FORCE_STOP_PROCESSES
  Push $0
  Push $1
  Push $9
  System::Call 'kernel32::GetCurrentProcessId()i.r9'
  ; 1) 같은 사용자 세션의 OPRN Studio 프로세스 트리 일괄 종료(렌더러·GPU·AI 워커·MCP 포함)
  ;    nsExec 는 cmd.exe 를 거치지 않으므로 USERNAME 환경 변수를 직접 읽어 넣는다.
  ReadEnvStr $1 "USERNAME"
  ${If} $1 != ""
    nsExec::Exec `"$SYSDIR\taskkill.exe" /F /T /IM "${APP_EXECUTABLE_FILENAME}" /FI "USERNAME eq $1"`
  ${Else}
    nsExec::Exec `"$SYSDIR\taskkill.exe" /F /T /IM "${APP_EXECUTABLE_FILENAME}"`
  ${EndIf}
  Pop $0
  ; 2) 설치 폴더 또는 에이전트 폴더에서 실행 중인 잔여 프로세스(node/claude/codex 등) 종료
  ;    경로를 환경 변수로 넘기고 끝 역슬래시(`\`) 경계를 강제해 형제 폴더(예: Programs\oprn-tools) 오탐을 막는다.
  IfFileExists "$SYSDIR\WindowsPowerShell\v1.0\powershell.exe" 0 +5
    System::Call 'kernel32::SetEnvironmentVariable(t "OPRN_UNINST_DIR", t "$INSTDIR")'
    System::Call 'kernel32::SetEnvironmentVariable(t "OPRN_UNINST_SELF_PID", t "$9")'
    nsExec::Exec `"$SYSDIR\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -NonInteractive -ExecutionPolicy Bypass -Command "$$me=[int]$$env:OPRN_UNINST_SELF_PID; $$la=$$env:LOCALAPPDATA; $$roots=@($$env:OPRN_UNINST_DIR,(Join-Path $$la 'Programs\oprn'),(Join-Path $$la 'Programs\OPRN Studio'),(Join-Path $$la 'OPRN Studio\agents')) | Where-Object { $$_ -and $$_.Length -gt 4 } | ForEach-Object { $$_.TrimEnd('\') + '\' }; Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object { $$_.ProcessId -ne $$me -and $$_.ExecutablePath } | ForEach-Object { $$p=$$_.ExecutablePath; foreach($$r in $$roots){ if($$p.StartsWith($$r,[System.StringComparison]::OrdinalIgnoreCase)){ Stop-Process -Id $$_.ProcessId -Force -ErrorAction SilentlyContinue; break } } }"`
    Pop $0
  Sleep 400
  Pop $9
  Pop $1
  Pop $0
!macroend

; 경로가 보호 대상(`문서\OPRN Games` 또는 그 상위 폴더, 사용자 홈·AppData 루트 등)인지 검사한다.
; 결과는 _OUTVAR 에 "1"(보호/삭제금지) 또는 "0"(안전) 으로 반환한다.
!macro OPRN_CHECK_PROTECTED_DIR _DIR _OUTVAR
  Push $3
  Push $4
  Push $5
  Push $6
  StrCpy ${_OUTVAR} "1"
  StrCpy $3 "${_DIR}"
  ; 끝 역슬래시 제거 정규화
  ${Do}
    StrCpy $4 $3 1 -1
    ${If} $4 == "\"
      StrCpy $3 $3 -1
    ${Else}
      ${Break}
    ${EndIf}
  ${Loop}

  StrLen $4 $3
  ${If} $4 > 4
    ; 주요 시스템/사용자 루트 자체 삭제 금지
    ${If} $3 != "$PROFILE"
    ${AndIf} $3 != "$DOCUMENTS"
    ${AndIf} $3 != "$APPDATA"
    ${AndIf} $3 != "$LOCALAPPDATA"
    ${AndIf} $3 != "$DESKTOP"
    ${AndIf} $3 != "$TEMP"
    ${AndIf} $3 != "$LOCALAPPDATA\Programs"
      ; 보호 폴더(`$DOCUMENTS\OPRN Games`) 자체, 상위 폴더, 또는 하위 프로젝트 폴더인지 양방향 경계 비교
      StrCpy $5 "$DOCUMENTS\OPRN Games\"
      StrCpy $6 "$3\"
      StrLen $4 $6
      StrCpy $5 $5 $4
      ${If} $5 != $6
        StrCpy $5 "$DOCUMENTS\OPRN Games\"
        StrLen $4 $5
        StrCpy $6 $6 $4
        ${If} $6 != $5
          StrCpy ${_OUTVAR} "0"
        ${EndIf}
      ${EndIf}
    ${EndIf}
  ${EndIf}
  Pop $6
  Pop $5
  Pop $4
  Pop $3
!macroend

!macro OPRN_FORCE_REMOVE_DIR _DIR
  Push $0
  Push $1
  Push $2
  Push $8
  StrCpy $0 "${_DIR}"
  !insertmacro OPRN_CHECK_PROTECTED_DIR "$0" $1
  ${If} $1 == "0"
  ${AndIf} ${FileExists} "$0\*.*"
    StrCpy $2 0
    ${Do}
      IntOp $2 $2 + 1
      ; 손상·읽기 전용·숨김 속성 해제
      IfFileExists "$SYSDIR\attrib.exe" 0 +3
        nsExec::Exec `"$SYSDIR\attrib.exe" -R -H -S "$0\*.*" /S /D`
        Pop $8
      SetOutPath $TEMP
      ClearErrors
      RMDir /r "$0"
      ${IfNot} ${FileExists} "$0\*.*"
        ${Break}
      ${EndIf}
      !insertmacro OPRN_FORCE_STOP_PROCESSES
      Sleep 500
    ${LoopUntil} $2 >= 5

    ; 5회 재시도 후에도 잠긴 파일이 남으면 TEMP 로 이름 변경해 원래 경로를 즉시 비우고 재부팅 시 삭제 예약 시도.
    ; 비관리자 권한에서는 /REBOOTOK 등록이 실패할 수 있으므로 Errors 플래그를 검사해 성공/미완료 상태를 정확히 구분한다.
    ${If} ${FileExists} "$0\*.*"
      System::Call 'kernel32::GetTickCount()i.r8'
      ClearErrors
      Rename "$0" "$TEMP\oprn-uninstall-pending-$8"
      ${IfNot} ${Errors}
        ClearErrors
        RMDir /r /REBOOTOK "$TEMP\oprn-uninstall-pending-$8"
        ${If} ${Errors}
          StrCpy $oprnCleanupIncomplete "1"
        ${Else}
          StrCpy $oprnNeedsReboot "1"
        ${EndIf}
      ${Else}
        ClearErrors
        RMDir /r /REBOOTOK "$0"
        ${If} ${Errors}
          StrCpy $oprnCleanupIncomplete "1"
        ${Else}
          StrCpy $oprnNeedsReboot "1"
        ${EndIf}
      ${EndIf}
      ClearErrors
    ${EndIf}
  ${EndIf}
  Pop $8
  Pop $2
  Pop $1
  Pop $0
!macroend

!macro OPRN_CLEAN_TEMP_DIRS
  Push $0
  Push $1
  FindFirst $0 $1 "$TEMP\oprn-asset-browser-*"
  ${DoWhile} $1 != ""
    ${If} $1 != "."
    ${AndIf} $1 != ".."
      RMDir /r "$TEMP\$1"
    ${EndIf}
    FindNext $0 $1
  ${Loop}
  FindClose $0
  Pop $1
  Pop $0
!macroend

!macro OPRN_CLEAN_REGISTRY
  DeleteRegKey SHELL_CONTEXT "${UNINSTALL_REGISTRY_KEY}"
  !ifdef UNINSTALL_REGISTRY_KEY_2
    DeleteRegKey SHELL_CONTEXT "${UNINSTALL_REGISTRY_KEY_2}"
  !endif
  DeleteRegKey SHELL_CONTEXT "${INSTALL_REGISTRY_KEY}"
  ; 런타임에 app.setAsDefaultProtocolClient("oprn") 가 등록한 URI 스킴 제거
  DeleteRegKey HKCU "Software\Classes\oprn"
!macroend

!macro OPRN_CLEAN_ARTIFACTS _PURGE_DATA
  ; 레지스트리가 손상돼 ShortcutName 이 비어 있어도 알려진 바로 가기 정리
  Delete "$DESKTOP\${PRODUCT_FILENAME}.lnk"
  Delete "$SMPROGRAMS\${PRODUCT_FILENAME}.lnk"
  Delete "$SMPROGRAMS\${PRODUCT_FILENAME}\${PRODUCT_FILENAME}.lnk"
  RMDir "$SMPROGRAMS\${PRODUCT_FILENAME}"

  ; 대용량 자동 업데이트 캐시(installer.exe·pending·blockmap, 700MB~1.4GB) 정리
  !insertmacro OPRN_FORCE_REMOVE_DIR "$LOCALAPPDATA\${APP_PACKAGE_NAME}-updater"
  !insertmacro OPRN_CLEAN_TEMP_DIRS

  ${If} "${_PURGE_DATA}" == "1"
    ; 앱 설정·캐시·IndexedDB·설치된 에이전트 CLI 완전 제거 (문서\OPRN Games 는 절대 유지)
    !insertmacro OPRN_FORCE_REMOVE_DIR "$APPDATA\${PRODUCT_FILENAME}"
    !insertmacro OPRN_FORCE_REMOVE_DIR "$APPDATA\${APP_PACKAGE_NAME}"
    !insertmacro OPRN_FORCE_REMOVE_DIR "$LOCALAPPDATA\${PRODUCT_FILENAME}"
  ${EndIf}

  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, i 0, i 0)'
!macroend

!macro customHeader
  Var /GLOBAL oprnNeedsReboot
  Var /GLOBAL oprnCleanupIncomplete
  Var /GLOBAL oprnPurgeData
  !ifdef BUILD_UNINSTALLER
    Var /GLOBAL oprnInteractiveUninstall
  !endif
!macroend

!macro customCheckAppRunning
  ${If} ${isUpdated}
    ; 자동 업데이트 시 기존 앱이 스스로 저장·종료할 시간을 잠시 준다
    Sleep 600
  ${EndIf}
  !insertmacro OPRN_FORCE_STOP_PROCESSES
!macroend

!macro customInit
  StrCpy $oprnNeedsReboot "0"
  StrCpy $oprnCleanupIncomplete "0"
  StrCpy $oprnPurgeData "0"

  ; 설치기 자체 복구 제거 모드: `OPRN.Studio-Setup.exe --uninstall` 또는 `/UNINSTALL`
  ; (완전 삭제: `--uninstall --purge` 또는 `/UNINSTALL --purge`)
  ; 설치 폴더나 Uninstall exe 가 완전히 손상·유실됐을 때도 설치기만으로 깨끗하게 삭제한다.
  Push $R5
  Push $R6
  Push $R7
  Push $R8
  StrCpy $R5 "0"
  StrCpy $R6 "0"
  ${GetParameters} $R7
  ClearErrors
  ${GetOptions} $R7 "--uninstall" $R8
  ${IfNot} ${Errors}
    StrCpy $R5 "1"
  ${EndIf}
  ClearErrors
  ${GetOptions} $R7 "/UNINSTALL" $R8
  ${IfNot} ${Errors}
    StrCpy $R5 "1"
  ${EndIf}

  ${If} $R5 == "1"
    ClearErrors
    ${GetOptions} $R7 "/S" $R8
    ${IfNot} ${Errors}
      StrCpy $R6 "1"
    ${EndIf}
    ClearErrors
    ${GetOptions} $R7 "--purge" $R8
    ${IfNot} ${Errors}
      StrCpy $oprnPurgeData "1"
    ${EndIf}
    ClearErrors
    ${GetOptions} $R7 "--delete-app-data" $R8
    ${IfNot} ${Errors}
      StrCpy $oprnPurgeData "1"
    ${EndIf}

    ${If} $R6 == "0"
    ${AndIf} $oprnPurgeData != "1"
      ; /S 가 아님을 이미 확인했으므로 /SD 를 두지 않아 대화상자가 항상 표시된다.
      MessageBox MB_YESNOCANCEL|MB_ICONQUESTION \
        "OPRN Studio 복구 제거를 실행합니다.$\r$\n$\r$\n설정·캐시·설치된 AI 에이전트까지 모두 삭제할까요?$\r$\n$\r$\n• 예(Y): 완전 삭제 (손상·실행 오류 복구 권장)$\r$\n• 아니요(N): 프로그램만 삭제 (설정·캐시 유지)$\r$\n• 취소: 제거 중단$\r$\n$\r$\n※ 문서\OPRN Games 폴더의 게임 프로젝트는 삭제되지 않습니다." \
        IDYES oprn_setup_uninst_purge IDNO oprn_setup_uninst_keep
      Quit
      oprn_setup_uninst_purge:
        StrCpy $oprnPurgeData "1"
      oprn_setup_uninst_keep:
    ${EndIf}

    !insertmacro OPRN_FORCE_STOP_PROCESSES
    ReadRegStr $R8 SHELL_CONTEXT "${INSTALL_REGISTRY_KEY}" InstallLocation
    ${If} $R8 != ""
      !insertmacro OPRN_FORCE_REMOVE_DIR "$R8"
    ${EndIf}
    !insertmacro OPRN_FORCE_REMOVE_DIR "$INSTDIR"
    !insertmacro OPRN_FORCE_REMOVE_DIR "$LOCALAPPDATA\Programs\${APP_PACKAGE_NAME}"
    !insertmacro OPRN_FORCE_REMOVE_DIR "$LOCALAPPDATA\Programs\${PRODUCT_FILENAME}"
    !insertmacro OPRN_CLEAN_ARTIFACTS "$oprnPurgeData"
    !insertmacro OPRN_CLEAN_REGISTRY

    ${If} $R6 == "0"
      ${If} $oprnCleanupIncomplete == "1"
        MessageBox MB_OK|MB_ICONEXCLAMATION \
          "OPRN Studio 등록 정보는 제거되었지만 사용 중이던 일부 파일이 남아 있습니다.$\r$\n$\r$\nWindows를 다시 시작하거나 관리자 권한으로 복구 제거를 다시 실행해 주세요.$\r$\n(문서\OPRN Games 폴더의 게임 프로젝트는 그대로 보존되었습니다.)"
      ${ElseIf} $oprnNeedsReboot == "1"
        MessageBox MB_OK|MB_ICONINFORMATION \
          "OPRN Studio 복구 제거가 거의 완료되었습니다.$\r$\n$\r$\n사용 중이던 일부 파일은 Windows를 다시 시작하면 자동으로 정리됩니다.$\r$\n(문서\OPRN Games 폴더의 게임 프로젝트는 그대로 보존되었습니다.)"
      ${Else}
        MessageBox MB_OK|MB_ICONINFORMATION \
          "OPRN Studio가 깔끔하게 제거되었습니다.$\r$\n(문서\OPRN Games 폴더의 게임 프로젝트는 그대로 보존되었습니다.)"
      ${EndIf}
    ${EndIf}

    Pop $R8
    Pop $R7
    Pop $R6
    Pop $R5
    ${If} $oprnCleanupIncomplete == "1"
      SetErrorLevel 1
    ${Else}
      SetErrorLevel 0
    ${EndIf}
    Quit
  ${EndIf}
  Pop $R8
  Pop $R7
  Pop $R6
  Pop $R5
!macroend

; 기존 설치의 Uninstall exe 가 없거나 손상·비정상 종료해도 재설치/복구를 중단하지 않고 자가 복구한다.
!macro OPRN_RECOVER_FAILED_OLD_UNINSTALL
  Push $R9
  StrCpy $R9 "0"
  IfErrors 0 +2
    StrCpy $R9 "1"
  ${If} $R0 != 0
    StrCpy $R9 "1"
  ${EndIf}

  ${If} $R9 == "1"
    ClearErrors
    DetailPrint "Previous uninstaller is missing or damaged (exit $R0). Running recovery cleanup..."
    !insertmacro OPRN_FORCE_STOP_PROCESSES
    Push $R8
    ReadRegStr $R8 SHELL_CONTEXT "${INSTALL_REGISTRY_KEY}" InstallLocation
    ${If} $R8 != ""
      !insertmacro OPRN_FORCE_REMOVE_DIR "$R8"
    ${EndIf}
    ${If} $INSTDIR != ""
    ${AndIf} $INSTDIR != $R8
      !insertmacro OPRN_FORCE_REMOVE_DIR "$INSTDIR"
    ${EndIf}
    Pop $R8
    ; 손상된 이전 업데이트 대기 파일·blockmap 정리 (재설치 후 자동 업데이트 꼬임 방지)
    RMDir /r "$LOCALAPPDATA\${APP_PACKAGE_NAME}-updater\pending"
    Delete "$LOCALAPPDATA\${APP_PACKAGE_NAME}-updater\current.blockmap"
    DeleteRegKey SHELL_CONTEXT "${UNINSTALL_REGISTRY_KEY}"
    !ifdef UNINSTALL_REGISTRY_KEY_2
      DeleteRegKey SHELL_CONTEXT "${UNINSTALL_REGISTRY_KEY_2}"
    !endif
    DeleteRegKey SHELL_CONTEXT "${INSTALL_REGISTRY_KEY}"
    StrCpy $R0 0
    ClearErrors
  ${EndIf}
  Pop $R9
!macroend

!macro customUnInstallCheck
  !insertmacro OPRN_RECOVER_FAILED_OLD_UNINSTALL
!macroend

!macro customUnInstallCheckCurrentUser
  !insertmacro OPRN_RECOVER_FAILED_OLD_UNINSTALL
!macroend

!macro customUnInit
  StrCpy $oprnNeedsReboot "0"
  StrCpy $oprnCleanupIncomplete "0"
  StrCpy $oprnPurgeData "0"
  StrCpy $oprnInteractiveUninstall "0"

  Push $R5
  Push $R6
  Push $R7
  ${GetParameters} $R5
  ClearErrors
  ${GetOptions} $R5 "--delete-app-data" $R6
  ${IfNot} ${Errors}
    StrCpy $oprnPurgeData "1"
  ${EndIf}
  ClearErrors
  ${GetOptions} $R5 "--purge" $R6
  ${IfNot} ${Errors}
    StrCpy $oprnPurgeData "1"
  ${EndIf}

  ; un.onInit 은 ONE_CLICK 에서 SetSilent silent 를 미리 부르므로, 실제 /S 인자와 --updated 로 대화형 여부를 판별한다.
  StrCpy $R7 "0"
  ClearErrors
  ${GetOptions} $R5 "/S" $R6
  ${IfNot} ${Errors}
    StrCpy $R7 "1"
  ${EndIf}

  ${If} $R7 == "0"
  ${AndIfNot} ${isUpdated}
    StrCpy $oprnInteractiveUninstall "1"
    ${If} $oprnPurgeData != "1"
      ; ONE_CLICK 의 un.onInit 이 SetSilent silent 를 이미 호출했으므로, /SD 를 빼야 대화형 프롬프트가 실제로 표시된다.
      ; (/S 와 --updated 경로는 바깥 If 에서 이미 차단되므로 무음 실행을 방해하지 않는다.)
      MessageBox MB_YESNOCANCEL|MB_ICONQUESTION \
        "설정·캐시·설치된 AI 에이전트까지 모두 삭제할까요?$\r$\n$\r$\n• 예(Y): 완전 삭제 (앱 손상·실행 오류 복구 권장)$\r$\n• 아니요(N): 프로그램만 삭제 (설정·로그인·캐시 유지)$\r$\n• 취소: 제거 중단$\r$\n$\r$\n※ 문서\OPRN Games 폴더의 게임 프로젝트는 삭제되지 않습니다." \
        IDYES oprn_uninst_purge IDNO oprn_uninst_keep
      Quit
      oprn_uninst_purge:
        StrCpy $oprnPurgeData "1"
      oprn_uninst_keep:
    ${EndIf}
  ${EndIf}
  Pop $R7
  Pop $R6
  Pop $R5
!macroend

!macro customUnInstall
  !insertmacro OPRN_FORCE_STOP_PROCESSES
!macroend

!macro customRemoveFiles
  ${If} ${isUpdated}
    ; 자동 업데이트 중 교체: 일시적 백신/핸들 잠금을 견디도록 최대 5회 재시도
    Push $R4
    Push $R1
    StrCpy $R4 0
    ${Do}
      IntOp $R4 $R4 + 1
      RMDir /r "$PLUGINSDIR\old-install"
      CreateDirectory "$PLUGINSDIR\old-install"
      Push ""
      Call un.atomicRMDir
      Pop $R0
      ${If} $R0 == 0
        ${Break}
      ${EndIf}
      DetailPrint "File busy during update ($R0), retry $R4/5..."
      Push ""
      Call un.restoreFiles
      ; un.restoreFiles 반환값(0)은 별도 레지스터($R1)로 받아 $R0(잠긴 파일 상태)를 덮어쓰지 않는다.
      Pop $R1
      !insertmacro OPRN_FORCE_STOP_PROCESSES
      Sleep 600
    ${LoopUntil} $R4 >= 5
    Pop $R1
    Pop $R4

    ${If} $R0 != 0
      ; 5회 재시도 후에도 잠긴 파일이 있으면 업데이트를 깨뜨리지 않고 강제 격리 제거로 폴백
      DetailPrint "Fallback recovery cleanup for busy path: $R0"
      !insertmacro OPRN_FORCE_REMOVE_DIR "$INSTDIR"
    ${Else}
      SetOutPath $TEMP
      RMDir /r "$INSTDIR"
    ${EndIf}
  ${Else}
    ; 일반 제거 / 손상 복구 제거
    !insertmacro OPRN_FORCE_REMOVE_DIR "$INSTDIR"
    ${If} "$INSTDIR" != "$LOCALAPPDATA\Programs\${APP_PACKAGE_NAME}"
      !insertmacro OPRN_FORCE_REMOVE_DIR "$LOCALAPPDATA\Programs\${APP_PACKAGE_NAME}"
    ${EndIf}
    ${If} "$INSTDIR" != "$LOCALAPPDATA\Programs\${PRODUCT_FILENAME}"
      !insertmacro OPRN_FORCE_REMOVE_DIR "$LOCALAPPDATA\Programs\${PRODUCT_FILENAME}"
    ${EndIf}

    !insertmacro OPRN_CLEAN_ARTIFACTS "$oprnPurgeData"
    !insertmacro OPRN_CLEAN_REGISTRY

    ${If} $oprnInteractiveUninstall == "1"
      ${If} $oprnCleanupIncomplete == "1"
        MessageBox MB_OK|MB_ICONEXCLAMATION \
          "OPRN Studio 등록 정보는 제거되었지만 사용 중이던 일부 파일이 남아 있습니다.$\r$\n$\r$\nWindows를 다시 시작하거나 관리자 권한으로 복구 제거를 다시 실행해 주세요.$\r$\n(문서\OPRN Games 폴더의 게임 프로젝트는 그대로 보존되었습니다.)"
      ${ElseIf} $oprnNeedsReboot == "1"
        MessageBox MB_OK|MB_ICONINFORMATION \
          "OPRN Studio 제거가 거의 완료되었습니다.$\r$\n$\r$\n사용 중이던 일부 파일은 Windows를 다시 시작하면 자동으로 정리됩니다.$\r$\n(문서\OPRN Games 폴더의 게임 프로젝트는 그대로 보존되었습니다.)"
      ${Else}
        MessageBox MB_OK|MB_ICONINFORMATION \
          "OPRN Studio가 깔끔하게 제거되었습니다.$\r$\n(문서\OPRN Games 폴더의 게임 프로젝트는 그대로 보존되었습니다.)"
      ${EndIf}
    ${EndIf}
  ${EndIf}
!macroend
