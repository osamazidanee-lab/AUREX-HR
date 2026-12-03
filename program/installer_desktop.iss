; OZ_HR - Windows installer (Inno Setup 6).  Compile: build.bat does it automatically,
; or open this file in Inno Setup and press F9.
#define AppName "OZ_HR"
#define AppVer "5.3.12"
#define AppPub "Osama Zidan - IT & Communication Technology"
#define ArabicIsl CompilerPath + "Languages\Arabic.isl"

[Setup]
AppId={{C4A8E7D2-61B5-4F93-8E0A-5D3B7C192F84}
AppName={#AppName}
AppVersion={#AppVer}
AppPublisher={#AppPub}
DefaultDirName={autopf}\OZ_HR
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
UninstallDisplayName={#AppName}
UninstallDisplayIcon={app}\OZ_HR.exe
SetupIconFile=assets\oz_logo.ico
WizardStyle=modern
WizardImageFile=assets\oz_wizard_large.bmp
WizardSmallImageFile=assets\oz_wizard_small.bmp
OutputDir=installer_output
OutputBaseFilename=OZ_HR_Setup_{#AppVer}
Compression=lzma2/max
SolidCompression=yes
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes
RestartApplications=no
AllowNoIcons=yes
SetupLogging=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
#if FileExists(ArabicIsl)
Name: "arabic"; MessagesFile: "{#ArabicIsl}"
#endif

[CustomMessages]
english.TaskDesktop=Create a Desktop icon
english.TaskUninstallIcon=Create an "Uninstall" icon on the Desktop
english.RunNow=Run OZ_HR now
english.DeleteData=Do you also want to permanently delete the program data (database, backups, settings)?%n%nChoose No to keep the data so a later reinstall continues where you stopped.
arabic.TaskDesktop=إنشاء أيقونة على سطح المكتب
arabic.TaskUninstallIcon=إنشاء أيقونة «إزالة البرنامج» على سطح المكتب
arabic.RunNow=تشغيل OZ_HR الآن
arabic.DeleteData=هل تريد أيضاً حذف بيانات البرنامج نهائياً (قاعدة البيانات والنسخ والإعدادات)؟%n%nاختر «لا» للإبقاء على البيانات لتكمل من حيث توقفت عند إعادة التثبيت.

[Tasks]
Name: "desktopicon"; Description: "{cm:TaskDesktop}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "uninstallicon"; Description: "{cm:TaskUninstallIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "dist\OZ_HR.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "assets\oz_uninstall.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\OZ_HR.exe"
Name: "{autoprograms}\Uninstall {#AppName}"; Filename: "{uninstallexe}"; IconFilename: "{app}\uninstall.ico"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\OZ_HR.exe"; Tasks: desktopicon
Name: "{autodesktop}\Uninstall {#AppName}"; Filename: "{uninstallexe}"; IconFilename: "{app}\uninstall.ico"; Tasks: uninstallicon

[InstallDelete]
Type: files; Name: "{userdesktop}\ZKAttendancePro4.exe"
Type: files; Name: "{commondesktop}\ZKAttendancePro4.exe"

[Run]
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall delete rule name=""OZ_HR Mobile"""; Flags: runhidden
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall add rule name=""OZ_HR Mobile"" dir=in action=allow program=""{app}\OZ_HR.exe"" protocol=TCP profile=private enable=yes"; Flags: runhidden
Filename: "{app}\OZ_HR.exe"; Description: "{cm:RunNow}"; Flags: nowait postinstall skipifsilent

[UninstallRun]
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall delete rule name=""OZ_HR Mobile"""; Flags: runhidden; RunOnceId: "DelFwMobile"

[Code]
const
  AppKey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{C4A8E7D2-61B5-4F93-8E0A-5D3B7C192F84}_is1';

procedure KillApp();
var R: Integer;
begin
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/f /im ZKAttendancePro4.exe', '', SW_HIDE, ewWaitUntilTerminated, R);
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/f /im OZ_HR.exe', '', SW_HIDE, ewWaitUntilTerminated, R);
end;

function TryUninstall(Root: Integer): Boolean;
var S: String; R: Integer;
begin
  Result := False;
  if RegQueryStringValue(Root, AppKey, 'UninstallString', S) then
  begin
    S := RemoveQuotes(S);
    if FileExists(S) then
    begin
      Exec(S, '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART', '', SW_HIDE, ewWaitUntilTerminated, R);
      Sleep(2500);
      Result := True;
    end;
  end;
end;

procedure RemovePrevious();
var Found: Boolean;
begin
  KillApp();
  Found := TryUninstall(HKLM64);
  if TryUninstall(HKLM32) then Found := True;
  if TryUninstall(HKCU) then Found := True;
  { بقايا نسخ قديمة بلا مُزيل }
  DeleteFile(ExpandConstant('{userdesktop}\ZKAttendancePro4.exe'));
  DeleteFile(ExpandConstant('{commondesktop}\ZKAttendancePro4.exe'));
  DeleteFile(ExpandConstant('{autopf}\ZKAttendance\ZKAttendancePro4.exe'));
  DeleteFile(ExpandConstant('{autopf}\ZKAttendancePro\ZKAttendancePro4.exe'));
  if Found and (not WizardSilent) then
    Log('Previous version removed (data kept).');
end;

function InitializeSetup(): Boolean;
begin
  Result := True;
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssInstall then RemovePrevious();
end;

function InitializeUninstall(): Boolean;
begin
  KillApp();
  Result := True;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  { إزالة يدوية = يُحذف ترخيص هذا الجهاز؛ الكود المستهلك يبقى مسجلاً فيطلب التثبيت القادم كوداً جديداً.
    الترقية تتم بإزالة صامتة (/VERYSILENT) فلا يُحذف الترخيص عند التحديث. }
  if (CurUninstallStep = usUninstall) and (not UninstallSilent()) then
    DeleteFile(ExpandConstant('{userappdata}\ZKAttendancePro4\license.dat'));
  if CurUninstallStep = usPostUninstall then
  begin
    if (not UninstallSilent()) and
       (MsgBox(ExpandConstant('{cm:DeleteData}'), mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES) then
    begin
      DelTree(ExpandConstant('{userappdata}\ZKAttendancePro4'), True, True, True);
          end;
  end;
end;
