param(
    [switch]$WithCrem,
    [switch]$WithMolcano,
    [switch]$Full,
    [switch]$Dev,
    [string]$CremDb = "",
    [switch]$SkipFragmentDatabase
)

$ErrorActionPreference = "Stop"

$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"

if ($Full) {
    $WithCrem = $true
    $WithMolcano = $true
}
if ($Dev) {
    $WithCrem = $true
}

Set-Location -LiteralPath $ProjectRoot

if (-not (Test-Path -LiteralPath $VenvPython)) {
    python -m venv .venv
}

& $VenvPython -m pip install --upgrade pip

if ($Dev) {
    & $VenvPython -m pip install -e ".[dev]"
} elseif ($WithCrem) {
    & $VenvPython -m pip install -e ".[mcp,crem]"
} else {
    & $VenvPython -m pip install -e ".[mcp]"
}

if ($WithMolcano) {
    & (Join-Path $PSScriptRoot "install-molcano.ps1") `
        -ProjectRoot $ProjectRoot `
        -Python $VenvPython
}

if ($WithCrem -and -not $SkipFragmentDatabase) {
    $KnownCremDatabases = @(
        $CremDb,
        $env:MOLHANDS_CREM_DB,
        $env:MOLHANDS_CHANCE_CREM_DB
    )
    $ExistingCremDb = $KnownCremDatabases |
        Where-Object { $_ -and (Test-Path -LiteralPath $_ -PathType Leaf) } |
        Select-Object -First 1

    if ($ExistingCremDb) {
        & $VenvPython -m molhands --state-dir (Join-Path $ProjectRoot ".molhands") `
            data use-fragment-db $ExistingCremDb --scope all
        Write-Host "Configured existing CReM database: $ExistingCremDb"
    } else {
        & $VenvPython -m molhands --state-dir (Join-Path $ProjectRoot ".molhands") `
            data install-standard-fragment-db
    }
}

Write-Host ""
Write-Host "MolHands installation complete."
Write-Host "Core check:"
Write-Host "  .\.venv\Scripts\molhands.exe doctor"
Write-Host "MCP server:"
Write-Host "  .\.venv\Scripts\molhands-mcp.exe"
if (-not $WithCrem) {
    Write-Host 'Optional CReM fragment operations: .\scripts\install.ps1 -WithCrem'
}
if (-not $WithMolcano) {
    Write-Host 'Optional fused-ring backend: .\scripts\install.ps1 -WithMolcano'
}
