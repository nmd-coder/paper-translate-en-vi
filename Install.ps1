[CmdletBinding(SupportsShouldProcess)]
param(
    [string]$SkillsDirectory,
    [switch]$IncludePortableTools,
    [string]$ArchivePath,
    [ValidateSet('Codex', 'ClaudeCode', 'GeminiCLI', 'Antigravity')]
    [string]$Agent = 'Codex',
    [string]$Workspace
)

$ErrorActionPreference = 'Stop'
if ($ArchivePath -and -not $IncludePortableTools) {
    throw 'Use -IncludePortableTools when providing -ArchivePath.'
}
if ($SkillsDirectory -and $Workspace) {
    throw 'Choose either -SkillsDirectory or -Workspace.'
}

$agentPaths = @{
    Codex       = @{ User = '.agents/skills'; Project = '.agents/skills' }
    ClaudeCode  = @{ User = '.claude/skills'; Project = '.claude/skills' }
    GeminiCLI   = @{ User = '.gemini/skills'; Project = '.gemini/skills' }
    Antigravity = @{ User = '.gemini/config/skills'; Project = '.agents/skills' }
}
$customDestination = [bool]$SkillsDirectory
if (-not $customDestination) {
    $paths = $agentPaths[$Agent]
    if ($Workspace) {
        $project = Get-Item -LiteralPath $Workspace
        if ($project.PSProvider.Name -ne 'FileSystem' -or -not $project.PSIsContainer) {
            throw '-Workspace must point to an existing folder.'
        }
        $SkillsDirectory = Join-Path $project.FullName $paths.Project
    } else {
        $SkillsDirectory = Join-Path $env:USERPROFILE $paths.User
    }
}

$skillName = 'translate-paper-en-vi'
$source = Join-Path $PSScriptRoot "skills\$skillName"
$targetRoot = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($SkillsDirectory)
$target = Join-Path $targetRoot $skillName
$existingPaths = @($target)
if (-not $customDestination -and -not $Workspace -and $Agent -eq 'Codex') {
    $codexRoot = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE '.codex' }
    $existingPaths += Join-Path $codexRoot "skills\$skillName"
}
foreach ($path in $existingPaths) {
    if (Test-Path -LiteralPath $path) {
        throw "VietScholar already exists at $path"
    }
}
if (-not $PSCmdlet.ShouldProcess($target, 'Install VietScholar')) {
    return
}
[IO.Directory]::CreateDirectory($targetRoot) | Out-Null
$stagePrefix = ".$skillName-install-"
$stage = Join-Path $targetRoot ($stagePrefix + [Guid]::NewGuid().ToString('N'))
$entrypoint = Join-Path $stage 'SKILL.md'
try {
    Copy-Item -LiteralPath $source -Destination $stage -Recurse -Confirm:$false
    if (-not (Test-Path -LiteralPath $entrypoint -PathType Leaf)) {
        throw 'SKILL.md was not copied.'
    }
    if ($IncludePortableTools -and -not (Test-Path -LiteralPath (Join-Path $stage 'tools\extract_assets\extract_assets.exe'))) {
        & (Join-Path $stage 'scripts\Install-PortableTools.ps1') -ArchivePath $ArchivePath
    }
    [IO.Directory]::Move($stage, $target)
    Write-Output "Installed VietScholar at $target"
} finally {
    if (Test-Path -LiteralPath $stage) {
        $resolved = (Resolve-Path -LiteralPath $stage).ProviderPath
        if ($resolved -eq $stage -and $resolved.StartsWith((Join-Path $targetRoot $stagePrefix), [StringComparison]::OrdinalIgnoreCase)) {
            Remove-Item -LiteralPath $resolved -Recurse -Force
        }
    }
}
