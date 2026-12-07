$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$recoveryRoot = Join-Path $projectRoot 'Saved/EternalMistImport/Recovery'
$engineExe = 'C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
$reportRoot = Join-Path $projectRoot 'Saved/EternalMistImport'
$maps = Get-ChildItem (Join-Path $recoveryRoot 'Content/CastleofEternalMist') -Recurse -Filter '*.umap'
$results = @()
foreach ($map in $maps) {
    $relative = [IO.Path]::GetRelativePath((Join-Path $recoveryRoot 'Content'), $map.FullName).Replace('\','/')
    $package = '/Game/' + $relative.Substring(0,$relative.Length-5)
    $external = Join-Path $recoveryRoot ('Content/__ExternalActors__/' + $relative.Substring(0,$relative.Length-5))
    if (!(Test-Path -LiteralPath $external) -or !(Get-ChildItem -LiteralPath $external -Recurse -File)) { continue }
    if ($map.BaseName -eq 'PL_Crypt') { continue } # separately validated first
    $target = $package.Replace('/Game/CastleofEternalMist/','/Game/Asset/CastleofEternalMist/')
    $log = Join-Path $reportRoot ('Recover-' + $map.BaseName + '.log')
    & $engineExe (Join-Path $recoveryRoot 'Recovery.uproject') $package '-run=WorldPartitionBuilderCommandlet' '-builder=WorldPartitionRenameDuplicateBuilder' "-NewPackage=$target" '-Rename' '-SCCProvider=None' '-Unattended' '-NullRHI' '-nosplash' "-abslog=$log" *> ($log + '.stdout')
    $results += [pscustomobject]@{Map=$package;Target=$target;ExitCode=$LASTEXITCODE}
    $results | ConvertTo-Json | Set-Content (Join-Path $reportRoot 'recovery-worlds.json')
    if ($LASTEXITCODE -ne 0) { throw "World relocation failed: $package" }
}
