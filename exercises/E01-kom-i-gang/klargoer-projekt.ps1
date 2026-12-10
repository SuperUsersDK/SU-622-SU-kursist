# E01: prepares the exercise project in one go - copy, virtual environment with pytest, Git repository tagged "start".
# Run in PowerShell 7 (from any folder):
#     & "C:\Kursus\SU-622\exercises\E01-kom-i-gang\klargoer-projekt.ps1"
# Plain ASCII on purpose (ae/oe/aa), so every PowerShell can read it.
param(
    [string]$Target = (Join-Path $HOME 'lokalebooking')
)
$ErrorActionPreference = 'Stop'

$source = (Resolve-Path (Join-Path $PSScriptRoot '..\..\sample-project')).Path
if (Test-Path $Target) {
    Write-Host "Mappen $Target findes allerede, saa jeg roerer den ikke."
    Write-Host "Vil du starte forfra, saa omdoeb den foerst, fx: Rename-Item `"$Target`" lokalebooking-gammel"
    exit 1
}
if (-not (git config user.name) -or -not (git config user.email)) {
    Write-Host 'Git kender ikke dit navn og din e-mail endnu. Koer disse to linjer og derefter scriptet igen:'
    Write-Host '    git config --global user.name "Dit Navn"'
    Write-Host '    git config --global user.email "dig@firma.dk"'
    exit 1
}

$startFolder = (Get-Location).Path
Write-Host "1/4 Kopierer oevelsesprojektet til $Target"
Copy-Item -Recurse $source $Target
Set-Location $Target
Get-ChildItem -Directory -Recurse -Force -Include '.venv', '__pycache__', '.pytest_cache' |
    Remove-Item -Recurse -Force

Write-Host '2/4 Laver et virtuelt environment (.venv) og installerer pytest'
try {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'python -m venv fejlede' }
    & .venv\Scripts\python.exe -m pip install --quiet --disable-pip-version-check -r requirements-dev.txt
    if ($LASTEXITCODE -ne 0) { throw 'pip install fejlede (netvaerk eller proxy?)' }
}
catch {
    # Remove the half-made copy, so the script can simply be run again.
    Set-Location $startFolder
    Remove-Item -Recurse -Force $Target
    Write-Host "$($_.Exception.Message). Mappen $Target er fjernet igen, saa du kan koere scriptet igen - sig til instruktoeren."
    exit 1
}

Write-Host '3/4 Goer projektet til et Git-repository og saetter tagget "start" paa udgangspunktet'
git init --quiet
git -c core.safecrlf=false add .
git commit --quiet -m 'Udgangspunkt'
git tag start

Write-Host '4/4 Koerer testene'
& .venv\Scripts\python.exe -m pytest -q
if ($LASTEXITCODE -ne 0) { throw 'Testene er ikke groenne - sig til instruktoeren.' }

Write-Host ''
Write-Host "Klar. Projektet ligger i $Target, og tagget start markerer udgangspunktet."
Write-Host 'Aktiver environmentet i din terminal, foer du starter claude:'
Write-Host "    cd `"$Target`""
Write-Host '    .venv\Scripts\Activate.ps1'
