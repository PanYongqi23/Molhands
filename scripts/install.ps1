param(
    [string]$CremDb = "",
    [switch]$SkipFragmentDatabase
)

$ErrorActionPreference = "Stop"

$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$MolcanoRoot = Join-Path $ProjectRoot ".deps\MOLCANO"
$MolcanoUrl = "https://github.com/samsungDS-PoCs/MOLCANO.git"
$MolcanoCommit = "fb606b549c7dfd0974ef9a2508ad71f669aff169"

Set-Location -LiteralPath $ProjectRoot

if (-not (Test-Path -LiteralPath $VenvPython)) {
    python -m venv .venv
}

& $VenvPython -m pip install --upgrade pip
& $VenvPython -m pip install -e ".[mcp,dev]"

New-Item -ItemType Directory -Path (Join-Path $ProjectRoot ".deps") -Force | Out-Null
if (-not (Test-Path -LiteralPath (Join-Path $MolcanoRoot ".git"))) {
    git clone $MolcanoUrl $MolcanoRoot
}

git -C $MolcanoRoot fetch origin $MolcanoCommit
git -C $MolcanoRoot checkout $MolcanoCommit

# MOLCANO's converter only needs the following dependency surface. Its upstream
# requirements file also includes the full model-training stack, which MolHands
# does not require.
& $VenvPython -m pip install safe-mol selfies datamol python-Levenshtein
& $VenvPython -m pip install --no-deps -e (Join-Path $MolcanoRoot "third_party\t-SMILES-main")
& $VenvPython -m pip install --no-deps -e $MolcanoRoot

$ChemicalGofZip = Join-Path $MolcanoRoot "chemicalgof-master.zip"
if (-not (Test-Path -LiteralPath $ChemicalGofZip)) {
    throw "MOLCANO does not contain the expected chemicalgof archive: $ChemicalGofZip"
}
& $VenvPython -m pip install --no-deps $ChemicalGofZip

# chemicalgof pins an obsolete RDKit version. CReM needs a current version and
# MOLCANO's README explicitly recommends relaxing that pin.
& $VenvPython -m pip install --force-reinstall --no-deps "rdkit==2025.9.1"

$KnownCremDatabases = @(
    $CremDb,
    $env:MOLHANDS_CHANCE_CREM_DB,
    $env:MOLHANDS_CREM_DB,
    "E:\projects_data\impurity_parse\crem_fragment_dbs\chembl33_sa25_f5.db"
)
$ExistingCremDb = $KnownCremDatabases |
    Where-Object { $_ -and (Test-Path -LiteralPath $_ -PathType Leaf) } |
    Select-Object -First 1

if ($ExistingCremDb) {
    & $VenvPython -m molhands --state-dir (Join-Path $ProjectRoot ".molhands") `
        data use-fragment-db $ExistingCremDb --scope all
    Write-Host "Configured existing CReM database: $ExistingCremDb"
} elseif (-not $SkipFragmentDatabase) {
    & $VenvPython -m molhands --state-dir (Join-Path $ProjectRoot ".molhands") `
        data install-standard-fragment-db
} else {
    Write-Host "Skipped fragment database installation."
}

Write-Host ""
Write-Host "MolHands installation complete."
Write-Host "Run:"
Write-Host "  `$env:MOLHANDS_PROFILE = 'chance'"
Write-Host "  .\.venv\Scripts\molhands.exe doctor"
