; The PC app as one file: makensis -DNAME="…" -DKEY=… -DFROM=folder -DOUT=file -DART=folder -DSIZE=kilobytes tools/setup.nsi   (called by tools/setup.py)
; Installs for the person who starts it, without asking for administrator rights. Saved games are in %APPDATA% and stay when the game is removed.
Target amd64-unicode
SetCompressor /SOLID lzma
SetCompressorDictSize 32
!include MUI2.nsh
!include LogicLib.nsh
!include x64.nsh
!include WinVer.nsh
!define UN "Software\Microsoft\Windows\CurrentVersion\Uninstall\${KEY}"
Name "${NAME}"
OutFile "${OUT}"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\${NAME}"
InstallDirRegKey HKCU "${UN}" "InstallLocation"
BrandingText "${NAME}"
ManifestDPIAware true
VIProductVersion 1.2.0.0
VIAddVersionKey ProductName "${NAME}"
VIAddVersionKey FileDescription "${NAME} Setup"
VIAddVersionKey FileVersion "1.2"
VIAddVersionKey LegalCopyright " "
!define MUI_ICON "${ART}/icon.ico"
!define MUI_UNICON "${ART}/icon.ico"
!define MUI_WELCOMEFINISHPAGE_BITMAP "${ART}/side.bmp"
!define MUI_UNWELCOMEFINISHPAGE_BITMAP "${ART}/side.bmp"
!define MUI_WELCOMEPAGE_TITLE "${NAME}"
!define MUI_WELCOMEPAGE_TEXT "This puts the game on your computer, with an icon on the desktop and in the Start menu.$\r$\n$\r$\nIt needs Windows 10 or 11 and about ${MB} MB of space.$\r$\n$\r$\nClick Install to begin."
!define MUI_FINISHPAGE_TITLE "Ready to play"
!define MUI_FINISHPAGE_TEXT "${NAME} is installed. You find it on the desktop and in the Start menu."
!define MUI_FINISHPAGE_RUN "$INSTDIR\${NAME}.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Play now"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_ICONSTOP "${NAME} needs a 64-bit Windows 10 or 11." /SD IDOK
    Abort
  ${EndIf}
  ${IfNot} ${AtLeastWin10}
    MessageBox MB_ICONSTOP "${NAME} needs Windows 10 or 11." /SD IDOK
    Abort
  ${EndIf}
FunctionEnd
; the game may still be open: its files cannot be replaced then
!macro CLOSED U
Function ${U}closed
  again:
  IfFileExists "$INSTDIR\${NAME}.exe" 0 fine
  ClearErrors
  FileOpen $0 "$INSTDIR\${NAME}.exe" a
  IfErrors 0 free
  MessageBox MB_RETRYCANCEL|MB_ICONEXCLAMATION "${NAME} is still open. Please close it first." /SD IDCANCEL IDRETRY again
  Abort
  free:
  FileClose $0
  fine:
FunctionEnd
!macroend
!insertmacro CLOSED ""
!insertmacro CLOSED "un."
Section
  Call closed
  SetOutPath "$INSTDIR"
  File "${FROM}/${NAME}.exe"
  File "${FROM}/game.pak"
  File "${FROM}/av_libglesv2.dll"
  File "${FROM}/ANGLE license.txt"
  File "${FROM}/READ ME.txt"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateShortCut "$DESKTOP\${NAME}.lnk" "$INSTDIR\${NAME}.exe"
  CreateShortCut "$SMPROGRAMS\${NAME}.lnk" "$INSTDIR\${NAME}.exe"
  WriteRegStr HKCU "${UN}" "DisplayName" "${NAME}"
  WriteRegStr HKCU "${UN}" "DisplayVersion" "1.2"
  WriteRegStr HKCU "${UN}" "DisplayIcon" "$INSTDIR\${NAME}.exe"
  WriteRegStr HKCU "${UN}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UN}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegStr HKCU "${UN}" "QuietUninstallString" '"$INSTDIR\Uninstall.exe" /S'
  WriteRegDWORD HKCU "${UN}" "EstimatedSize" ${SIZE}
  WriteRegDWORD HKCU "${UN}" "NoModify" 1
  WriteRegDWORD HKCU "${UN}" "NoRepair" 1
SectionEnd
; only what was put there is taken away, file by file
Section Uninstall
  Call un.closed
  Delete "$INSTDIR\${NAME}.exe"
  Delete "$INSTDIR\game.pak"
  Delete "$INSTDIR\av_libglesv2.dll"
  Delete "$INSTDIR\ANGLE license.txt"
  Delete "$INSTDIR\READ ME.txt"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$DESKTOP\${NAME}.lnk"
  Delete "$SMPROGRAMS\${NAME}.lnk"
  DeleteRegKey HKCU "${UN}"
SectionEnd
