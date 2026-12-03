; OPRN Studio Standalone Recovery Uninstaller (NSIS)
;
; 목적:
;   설치 폴더(%LOCALAPPDATA%\Programs\oprn)나 기본 `Uninstall OPRN Studio.exe` 가
;   손상·유실·잠김 상태여도, 이 단독 실행 파일(~70KB) 하나로 OPRN Studio 를
;   안전하고 완전히 제거한다.
;
; 빌드: `npm run build:uninstaller` (scripts/build-uninstaller.mjs -> dist-packages/OPRN.Studio-Uninstaller.exe)
; 인자:
;   /S                 무음 실행 (대화상자 없음)
;   --purge            앱 설정·캐시·IndexedDB·설치된 AI 에이전트까지 완전 삭제
;   --delete-app-data  --purge 와 동일
;
; 보호:
;   사용자 프로젝트 폴더(`문서\OPRN Games`) 및 그 상위 폴더는 어떤 옵션에서도 절대 삭제하지 않는다.

Unicode true
SetCompressor zlib
RequestExecutionLevel user
ShowInstDetails show

!include "MUI2.nsh"
!include "LogicLib.nsh"
!include "FileFunc.nsh"
!include "x64.nsh"

!ifndef PRODUCT_NAME
  !define PRODUCT_NAME "OPRN Studio"
!endif
!ifndef APP_PACKAGE_NAME
  !define APP_PACKAGE_NAME "oprn"
!endif
!ifndef APP_GUID
  !define APP_GUID "0690da08-7a03-5d61-ad46-df8703f64cc8"
!endif
!ifndef VERSION
  !define VERSION "0.0.0"
!endif
!ifndef OUT_FILE
  !define OUT_FILE "OPRN.Studio-Uninstaller.exe"
!endif

!define APP_EXECUTABLE_FILENAME "${PRODUCT_NAME}.exe"
!define INSTALL_REGISTRY_KEY "Software\${APP_GUID}"
!define UNINSTALL_REGISTRY_KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_GUID}"

Name "${PRODUCT_NAME} 복구 제거 도구"
Caption "${PRODUCT_NAME} 복구 제거 도구"
BrandingText "${PRODUCT_NAME} Recovery Uninstaller ${VERSION}"
OutFile "${OUT_FILE}"

!ifdef ICON_PATH
  !define MUI_ICON "${ICON_PATH}"
!endif
!define MUI_FINISHPAGE_NOAUTOCLOSE
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Korean"
!insertmacro MUI_LANGUAGE "English"

Var oprnNeedsReboot
Var oprnCleanupIncomplete
Var oprnPurgeData
Var oprnRegInstallDir
Var oprnRegShortcutName
Var oprnRegMenuDir

!macro STANDALONE_STOP_PROCESSES
  Push $0
  Push $1
  Push $2
  Push $9
  System::Call 'kernel32::GetCurrentProcessId()i.r9'
  DetailPrint "실행 중인 ${PRODUCT_NAME} 프로세스 종료 중..."
  ReadEnvStr $1 "USERNAME"
  ${If} $1 != ""
    nsExec::Exec /TIMEOUT=5000 `"$SYSDIR\taskkill.exe" /F /IM "${APP_EXECUTABLE_FILENAME}" /FI "USERNAME eq $1"`
  ${Else}
    nsExec::Exec /TIMEOUT=5000 `"$SYSDIR\taskkill.exe" /F /IM "${APP_EXECUTABLE_FILENAME}"`
  ${EndIf}
  Pop $0
  StrCpy $2 ""
  ${If} ${RunningX64}
    ${If} ${FileExists} "$WINDIR\Sysnative\WindowsPowerShell\v1.0\powershell.exe"
      StrCpy $2 "$WINDIR\Sysnative\WindowsPowerShell\v1.0\powershell.exe"
    ${EndIf}
  ${EndIf}
  ${If} $2 == ""
    ${If} ${FileExists} "$SYSDIR\WindowsPowerShell\v1.0\powershell.exe"
      StrCpy $2 "$SYSDIR\WindowsPowerShell\v1.0\powershell.exe"
    ${EndIf}
  ${EndIf}
  ${If} $2 != ""
    System::Call 'kernel32::SetEnvironmentVariable(t "OPRN_UNINST_DIR", t "$oprnRegInstallDir")'
    System::Call 'kernel32::SetEnvironmentVariable(t "OPRN_UNINST_SELF_PID", t "$9")'
    nsExec::Exec /TIMEOUT=5000 `"$2" -NoProfile -NonInteractive -ExecutionPolicy Bypass -Command "$$me=[int]$$env:OPRN_UNINST_SELF_PID; $$la=$$env:LOCALAPPDATA; $$roots=@($$env:OPRN_UNINST_DIR,(Join-Path $$la 'Programs\${APP_PACKAGE_NAME}'),(Join-Path $$la 'Programs\${PRODUCT_NAME}'),(Join-Path $$la '${PRODUCT_NAME}\agents')) | Where-Object { $$_ -and $$_.Length -gt 4 } | ForEach-Object { $$_.TrimEnd('\') + '\' }; foreach($$p in [System.Diagnostics.Process]::GetProcesses()){ if($$p.Id -eq $$me){ continue }; $$f=$$null; try{ $$f=$$p.MainModule.FileName }catch{}; if(-not $$f){ continue }; foreach($$r in $$roots){ if($$f.StartsWith($$r,[System.StringComparison]::OrdinalIgnoreCase)){ try{ $$p.Kill() }catch{}; break } } }"`
    Pop $0
  ${EndIf}
  Sleep 250
  Pop $9
  Pop $2
  Pop $1
  Pop $0
!macroend

!macro STANDALONE_CHECK_PROTECTED_DIR _DIR _OUTVAR
  Push $3
  Push $4
  Push $5
  Push $6
  StrCpy ${_OUTVAR} "1"
  StrCpy $3 "${_DIR}"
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
    ${If} $3 != "$PROFILE"
    ${AndIf} $3 != "$DOCUMENTS"
    ${AndIf} $3 != "$APPDATA"
    ${AndIf} $3 != "$LOCALAPPDATA"
    ${AndIf} $3 != "$DESKTOP"
    ${AndIf} $3 != "$TEMP"
    ${AndIf} $3 != "$LOCALAPPDATA\Programs"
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

!macro STANDALONE_FORCE_REMOVE_DIR _DIR
  Push $0
  Push $1
  Push $2
  Push $8
  StrCpy $0 "${_DIR}"
  !insertmacro STANDALONE_CHECK_PROTECTED_DIR "$0" $1
  ${If} $1 == "0"
  ${AndIf} ${FileExists} "$0\*.*"
    DetailPrint "폴더 정리 중: $0"
    SetOutPath $TEMP
    ClearErrors
    RMDir /r "$0"
    ${If} ${FileExists} "$0\*.*"
      StrCpy $2 0
      ${Do}
        IntOp $2 $2 + 1
        ${If} $2 == 1
          DetailPrint "잠긴 파일 해제 재시도 ($2/3): $0"
          !insertmacro STANDALONE_STOP_PROCESSES
          ${If} ${FileExists} "$SYSDIR\attrib.exe"
            nsExec::Exec /TIMEOUT=10000 `"$SYSDIR\attrib.exe" -R -H -S "$0\*.*" /S /D`
            Pop $8
          ${EndIf}
        ${Else}
          DetailPrint "잠긴 파일 해제 재시도 ($2/3): $0"
        ${EndIf}
        SetOutPath $TEMP
        ClearErrors
        RMDir /r "$0"
        ${IfNot} ${FileExists} "$0\*.*"
          ${Break}
        ${EndIf}
        Sleep 400
      ${LoopUntil} $2 >= 3
    ${EndIf}

    ${If} ${FileExists} "$0\*.*"
      System::Call 'kernel32::GetTickCount()i.r8'
      ClearErrors
      Rename "$0" "$TEMP\oprn-uninstall-pending-$8"
      ${IfNot} ${Errors}
        ClearErrors
        RMDir /r /REBOOTOK "$TEMP\oprn-uninstall-pending-$8"
        ${If} ${Errors}
          DetailPrint "임시 경로로 격리했지만 관리자 권한이 없어 재부팅 삭제 예약에 실패했습니다: $TEMP\oprn-uninstall-pending-$8"
          StrCpy $oprnCleanupIncomplete "1"
        ${Else}
          DetailPrint "사용 중인 폴더를 임시 위치로 격리하고 재부팅 시 삭제 예약했습니다."
          StrCpy $oprnNeedsReboot "1"
        ${EndIf}
      ${Else}
        ClearErrors
        RMDir /r /REBOOTOK "$0"
        ${If} ${Errors}
          DetailPrint "잠긴 파일의 재부팅 삭제 예약에 실패했습니다(관리자 권한 필요): $0"
          StrCpy $oprnCleanupIncomplete "1"
        ${Else}
          DetailPrint "사용 중인 폴더의 재부팅 시 삭제를 예약했습니다: $0"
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

Function .onInit
  SetShellVarContext current
  ${If} ${RunningX64}
    SetRegView 64
  ${EndIf}

  StrCpy $oprnNeedsReboot "0"
  StrCpy $oprnCleanupIncomplete "0"
  StrCpy $oprnPurgeData "0"

  Push $R0
  Push $R1
  ${GetParameters} $R0
  ClearErrors
  ${GetOptions} $R0 "/S" $R1
  ${IfNot} ${Errors}
    SetSilent silent
  ${EndIf}
  ClearErrors
  ${GetOptions} $R0 "--purge" $R1
  ${IfNot} ${Errors}
    StrCpy $oprnPurgeData "1"
  ${EndIf}
  ClearErrors
  ${GetOptions} $R0 "--delete-app-data" $R1
  ${IfNot} ${Errors}
    StrCpy $oprnPurgeData "1"
  ${EndIf}

  ${IfNot} ${Silent}
    ${If} $oprnPurgeData != "1"
      MessageBox MB_YESNOCANCEL|MB_ICONQUESTION \
        "${PRODUCT_NAME} 복구 제거 도구입니다.$\r$\n손상되거나 삭제되지 않는 설치를 강제로 정리합니다.$\r$\n$\r$\n설정·캐시·설치된 AI 에이전트까지 모두 삭제할까요?$\r$\n$\r$\n• 예(Y): 완전 삭제 (손상·실행 오류 복구 권장)$\r$\n• 아니요(N): 프로그램만 삭제 (설정·로그인·캐시 유지)$\r$\n• 취소: 중단$\r$\n$\r$\n※ 문서\OPRN Games 폴더의 게임 프로젝트는 삭제되지 않습니다." \
        IDYES standalone_purge IDNO standalone_keep
      Quit
      standalone_purge:
        StrCpy $oprnPurgeData "1"
      standalone_keep:
    ${EndIf}
  ${EndIf}
  Pop $R1
  Pop $R0
FunctionEnd

Section "RecoverUninstall"
  SetShellVarContext current
  ${If} ${RunningX64}
    SetRegView 64
  ${EndIf}

  ReadRegStr $oprnRegInstallDir HKCU "${INSTALL_REGISTRY_KEY}" InstallLocation
  ReadRegStr $oprnRegShortcutName HKCU "${INSTALL_REGISTRY_KEY}" ShortcutName
  ReadRegStr $oprnRegMenuDir HKCU "${INSTALL_REGISTRY_KEY}" MenuDirectory

  ; 1. 모든 관련 프로세스 종료
  !insertmacro STANDALONE_STOP_PROCESSES

  ; 2. 설치 폴더 정리 (레지스트리 기록 경로 + 기본 경로 2종, 문서\OPRN Games 는 보호 가드로 차단)
  ${If} $oprnRegInstallDir != ""
    !insertmacro STANDALONE_FORCE_REMOVE_DIR "$oprnRegInstallDir"
  ${EndIf}
  !insertmacro STANDALONE_FORCE_REMOVE_DIR "$LOCALAPPDATA\Programs\${APP_PACKAGE_NAME}"
  !insertmacro STANDALONE_FORCE_REMOVE_DIR "$LOCALAPPDATA\Programs\${PRODUCT_NAME}"

  ; 3. 업데이터 캐시(700MB~1.4GB) 및 임시 폴더 정리
  !insertmacro STANDALONE_FORCE_REMOVE_DIR "$LOCALAPPDATA\${APP_PACKAGE_NAME}-updater"
  DetailPrint "임시 폴더 정리 중..."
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

  ; 4. 바로 가기 정리
  DetailPrint "바로 가기 정리 중..."
  Delete "$DESKTOP\${PRODUCT_NAME}.lnk"
  Delete "$SMPROGRAMS\${PRODUCT_NAME}.lnk"
  Delete "$SMPROGRAMS\${PRODUCT_NAME}\${PRODUCT_NAME}.lnk"
  RMDir "$SMPROGRAMS\${PRODUCT_NAME}"
  ${If} $oprnRegShortcutName != ""
    Delete "$DESKTOP\$oprnRegShortcutName.lnk"
    ${If} $oprnRegMenuDir != ""
      Delete "$SMPROGRAMS\$oprnRegMenuDir\$oprnRegShortcutName.lnk"
      RMDir "$SMPROGRAMS\$oprnRegMenuDir"
    ${Else}
      Delete "$SMPROGRAMS\$oprnRegShortcutName.lnk"
    ${EndIf}
  ${EndIf}

  ; 5. 완전 삭제 옵션 시 앱 설정·캐시·에이전트 정리 (문서\OPRN Games 는 절대 보호)
  ${If} $oprnPurgeData == "1"
    !insertmacro STANDALONE_FORCE_REMOVE_DIR "$APPDATA\${PRODUCT_NAME}"
    !insertmacro STANDALONE_FORCE_REMOVE_DIR "$APPDATA\${APP_PACKAGE_NAME}"
    !insertmacro STANDALONE_FORCE_REMOVE_DIR "$LOCALAPPDATA\${PRODUCT_NAME}"
  ${EndIf}

  ; 6. 레지스트리(설치된 앱 목록·설치 경로·oprn:// 프로토콜) 정리
  DetailPrint "레지스트리 및 프로토콜 핸들러 정리 중..."
  DeleteRegKey HKCU "${UNINSTALL_REGISTRY_KEY}"
  DeleteRegKey HKCU "${INSTALL_REGISTRY_KEY}"
  DeleteRegKey HKCU "Software\Classes\oprn"
  ; 32비트 뷰에 남아 있을 수 있는 잔여 키도 함께 정리
  ${If} ${RunningX64}
    SetRegView 32
    DeleteRegKey HKCU "${UNINSTALL_REGISTRY_KEY}"
    DeleteRegKey HKCU "${INSTALL_REGISTRY_KEY}"
    SetRegView 64
  ${EndIf}

  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, i 0, i 0)'

  ${If} $oprnCleanupIncomplete == "1"
    SetErrorLevel 1
  ${EndIf}

  ${IfNot} ${Silent}
    ${If} $oprnCleanupIncomplete == "1"
      MessageBox MB_OK|MB_ICONEXCLAMATION \
        "${PRODUCT_NAME} 등록 정보는 제거되었지만 사용 중이던 일부 파일이 남아 있습니다.$\r$\n$\r$\nWindows를 다시 시작하거나 관리자 권한으로 다시 실행해 주세요.$\r$\n(문서\OPRN Games 폴더의 게임 프로젝트는 그대로 보존되었습니다.)"
    ${ElseIf} $oprnNeedsReboot == "1"
      MessageBox MB_OK|MB_ICONINFORMATION \
        "${PRODUCT_NAME} 복구 제거가 거의 완료되었습니다.$\r$\n$\r$\n사용 중이던 일부 파일은 Windows를 다시 시작하면 자동으로 정리됩니다.$\r$\n(문서\OPRN Games 폴더의 게임 프로젝트는 그대로 보존되었습니다.)"
    ${Else}
      MessageBox MB_OK|MB_ICONINFORMATION \
        "${PRODUCT_NAME}가 깔끔하게 제거되었습니다.$\r$\n(문서\OPRN Games 폴더의 게임 프로젝트는 그대로 보존되었습니다.)"
    ${EndIf}
  ${EndIf}
SectionEnd
