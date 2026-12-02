param(
    [string]$ProjectRoot = "",
    [string]$Python = ""
)

$ErrorActionPreference = "Stop"

if (-not $ProjectRoot) {
    $ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
}
$ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path
if (-not $Python) {
    $Python = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
}
if (-not (Test-Path -LiteralPath $Python -PathType Leaf)) {
    throw "Python executable not found: $Python"
}

$MolcanoRoot = Join-Path $ProjectRoot ".deps\MOLCANO"
$MolcanoUrl = "https://github.com/samsungDS-PoCs/MOLCANO.git"
$MolcanoCommit = "fb606b549c7dfd0974ef9a2508ad71f669aff169"

New-Item -ItemType Directory -Path (Join-Path $ProjectRoot ".deps") -Force | Out-Null
if (-not (Test-Path -LiteralPath (Join-Path $MolcanoRoot ".git"))) {
    git clone $MolcanoUrl $MolcanoRoot
}

git -C $MolcanoRoot fetch origin $MolcanoCommit
git -C $MolcanoRoot checkout $MolcanoCommit

# The converter and deterministic assembly path do not require MOLCANO's full
# model-training stack.
& $Python -m pip install safe-mol selfies datamol python-Levenshtein
& $Python -m pip install --no-deps -e (Join-Path $MolcanoRoot "third_party\t-SMILES-main")
& $Python -m pip install --no-deps -e $MolcanoRoot

$ChemicalGofZip = Join-Path $MolcanoRoot "chemicalgof-master.zip"
if (-not (Test-Path -LiteralPath $ChemicalGofZip)) {
    throw "MOLCANO does not contain the expected chemicalgof archive: $ChemicalGofZip"
}
& $Python -m pip install --no-deps $ChemicalGofZip

# chemicalgof pins an older RDKit. Keep the RDKit version required by MolHands.
& $Python -m pip install --force-reinstall --no-deps "rdkit==2025.9.1"

Write-Host "MOLCANO fused-ring backend installed at $MolcanoRoot"
