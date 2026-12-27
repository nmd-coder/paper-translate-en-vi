[CmdletBinding()]
param([string]$ArchivePath)

$ErrorActionPreference = 'Stop'
$assetUrl = 'https://github.com/kiencang/Luka-Loop/releases/download/v1.1.94/luka-loop-win-x64.zip'
$expectedHash = 'FC26C477D042499907BD02F6C6EF1EA6ECA88B2B61D458C1E842F78750F72111'
$toolsRoot = Join-Path (Split-Path -Parent $PSScriptRoot) 'tools'
$destination = Join-Path $toolsRoot 'extract_assets'

if (Test-Path -LiteralPath $destination) {
    throw "Portable tools already exist at $destination"
}
if ($ArchivePath) {
    $archive = (Resolve-Path -LiteralPath $ArchivePath).ProviderPath
}

$stage = Join-Path $toolsRoot ('.setup-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $stage | Out-Null
try {
    if (-not $ArchivePath) {
        $archive = Join-Path $stage 'release.zip'
        Invoke-WebRequest -Uri $assetUrl -OutFile $archive -TimeoutSec 120
    }
    if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne $expectedHash) {
        throw 'Luka-Loop release checksum mismatch.'
    }

    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $prefix = 'luka-loop/tools/extract_assets/'
    $extractRoot = Join-Path $stage 'extract_assets'
    $zip = [IO.Compression.ZipFile]::OpenRead($archive)
    try {
        foreach ($entry in $zip.Entries) {
            if (-not $entry.FullName.StartsWith($prefix, [StringComparison]::Ordinal) -or -not $entry.Name) {
                continue
            }
            $relative = $entry.FullName.Substring($prefix.Length)
            $target = [IO.Path]::GetFullPath((Join-Path $extractRoot $relative))
            if (-not $target.StartsWith($extractRoot + '\', [StringComparison]::OrdinalIgnoreCase)) {
                throw "Unexpected archive entry: $relative"
            }
            [IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($target)) | Out-Null
            [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $target)
        }
    } finally {
        $zip.Dispose()
    }
    if (-not (Test-Path -LiteralPath (Join-Path $extractRoot 'extract_assets.exe') -PathType Leaf)) {
        throw 'The archive does not contain extract_assets.exe.'
    }
    [IO.Directory]::Move($extractRoot, $destination)
    Write-Output "Installed Luka-Loop v1.1.94 portable tools at $destination"
} finally {
    # Remove only this invocation's uniquely named staging directory.
    $resolved = (Resolve-Path -LiteralPath $stage).ProviderPath
    if ($resolved -eq $stage -and $resolved.StartsWith($toolsRoot + '\.setup-', [StringComparison]::OrdinalIgnoreCase)) {
        Remove-Item -LiteralPath $resolved -Recurse -Force
    }
}
