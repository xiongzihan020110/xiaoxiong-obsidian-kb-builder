$ErrorActionPreference = 'Stop'

$skillName = 'xiaoxiong-obsidian-kb-builder'
$repoUrl = 'https://github.com/xiongzihan020110/xiaoxiong-obsidian-kb-builder.git'

if ($env:SKILLS_DIR) {
    $targetRoot = $env:SKILLS_DIR
} elseif (Test-Path "$env:USERPROFILE\.workbuddy\skills") {
    $targetRoot = "$env:USERPROFILE\.workbuddy\skills"
} elseif (Test-Path "$env:USERPROFILE\.claude\skills") {
    $targetRoot = "$env:USERPROFILE\.claude\skills"
} elseif (Test-Path ".claude\skills") {
    $targetRoot = ".claude\skills"
} else {
    Write-Error "Cannot detect skills directory. Set SKILLS_DIR explicitly, e.g. `$env:SKILLS_DIR='C:\path\to\skills'; .\install.ps1"
    exit 1
}

$target = Join-Path $targetRoot $skillName

if (Test-Path $target) {
    if (Test-Path (Join-Path $target 'SKILL.md')) {
        Write-Output "ALREADY_INSTALLED: $target"
        exit 0
    }
    Write-Error "$target exists but is not a valid skill directory."
    exit 1
}

New-Item -ItemType Directory -Force -Path $targetRoot | Out-Null
$tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("skill-install-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $tmp | Out-Null

try {
    git clone --depth 1 $repoUrl (Join-Path $tmp $skillName)
    Move-Item -Path (Join-Path $tmp $skillName) -Destination $target -Force

    if (Test-Path (Join-Path $target 'SKILL.md')) {
        Write-Output "INSTALLED: $target"
    } else {
        Write-Error "Installation finished but SKILL.md is missing."
        exit 1
    }
} finally {
    if (Test-Path $tmp) {
        Remove-Item -Path $tmp -Recurse -Force
    }
}
