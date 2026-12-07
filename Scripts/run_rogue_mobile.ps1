param(
    [ValidateSet('Build','Configure','Smoke','Input','Automation')][string]$Mode='Smoke',
    [string]$Take='TakeNew',
    [string]$Cases=''
)
$ErrorActionPreference='Stop'
$projectRoot=Split-Path -Parent $PSScriptRoot
$projectFile=Join-Path $projectRoot 'Umbra.uproject'
$association=(Get-Content -Raw $projectFile | ConvertFrom-Json).EngineAssociation
$installs=Get-Content -Raw 'C:/ProgramData/Epic/UnrealEngineLauncher/LauncherInstalled.dat' | ConvertFrom-Json
$engine=($installs.InstallationList | Where-Object { $_.AppName -eq "UE_$association" } | Select-Object -First 1).InstallLocation
if (!$engine) { throw "No installed engine for project association $association" }
$existing=Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^UnrealEditor' -and $_.CommandLine -like '*Umbra.uproject*' }
if ($existing) { throw 'Umbra Editor is already running. Preserve its work; this runner never closes it.' }
$out=Join-Path $projectRoot 'Saved/RogueMobile'
New-Item -ItemType Directory -Force $out | Out-Null
if ($Mode -eq 'Build') {
    & (Join-Path $engine 'Engine/Build/BatchFiles/Build.bat') UmbraEditor Win64 Development "-Project=$projectFile" -WaitMutex
    exit $LASTEXITCODE
}
$projectArg=$projectFile.Replace('\','/')
$log=(Join-Path $out "$Take.log").Replace('\','/')
$argsText='"'+$projectArg+'" -unattended -nosplash -abslog="'+$log+'"'
if ($Mode -eq 'Automation') {
    $argsText+=' -nullrhi -ExecCmds="Automation RunTests Umbra.Rogue+Umbra.Skills.Branches.PointsAndSnapshots" -TestExit="Automation Test Queue Empty"'
    $argsText+=' -ReportExportPath="'+((Join-Path $out 'Automation').Replace('\','/'))+'"'
} else {
    $scriptName=if ($Mode -eq 'Configure') {'configure_rogue_mobile.py'} elseif ($Mode -eq 'Input') {'record_rogue_mobile_input.py'} else {'smoke_rogue_mobile.py'}
    $script=(Join-Path $PSScriptRoot $scriptName).Replace('\','/')
    $argsText+=' -ExecutePythonScript="'+$script+'"'
    if ($Mode -eq 'Configure') { $argsText+=' -nullrhi' } else { $argsText+=' -nosound -windowed -ResX=1280 -ResY=720' }
    $env:UMBRA_MOBILE_TAKE=$Take
    $env:UMBRA_MOBILE_CASES=$Cases
}
$style=if ($Mode -eq 'Input') {'Normal'} else {'Hidden'}
$process=Start-Process -FilePath (Join-Path $engine 'Engine/Binaries/Win64/UnrealEditor.exe') -ArgumentList $argsText -WindowStyle $style -PassThru -Wait
exit $process.ExitCode
