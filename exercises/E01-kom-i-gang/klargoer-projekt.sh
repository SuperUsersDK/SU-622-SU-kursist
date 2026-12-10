#!/usr/bin/env bash
# E01: prepares the exercise project in one go - copy, virtual environment with pytest, Git repository tagged "start".
# Run on macOS/Linux:  bash <kursusmappe>/exercises/E01-kom-i-gang/klargoer-projekt.sh [target folder]
set -euo pipefail

target="${1:-$HOME/lokalebooking}"
source_dir="$(cd "$(dirname "$0")/../../sample-project" && pwd)"

if [ -e "$target" ]; then
    echo "Mappen $target findes allerede, så jeg rører den ikke. Omdøb den først, hvis du vil starte forfra."
    exit 1
fi
if ! git config user.name >/dev/null || ! git config user.email >/dev/null; then
    echo 'Git kender ikke dit navn og din e-mail endnu. Kør disse to linjer og derefter scriptet igen:'
    echo '    git config --global user.name "Dit Navn"'
    echo '    git config --global user.email "dig@firma.dk"'
    exit 1
fi

start_folder="$PWD"
echo "1/4 Kopierer øvelsesprojektet til $target"
cp -R "$source_dir" "$target"
cd "$target"
find . -type d \( -name .venv -o -name __pycache__ -o -name .pytest_cache \) -prune -exec rm -rf {} +

echo "2/4 Laver et virtuelt environment (.venv) og installerer pytest"
if ! { python3 -m venv .venv &&
       .venv/bin/python -m pip install --quiet --disable-pip-version-check -r requirements-dev.txt; }; then
    # Remove the half-made copy, so the script can simply be run again.
    cd "$start_folder"
    rm -rf "$target"
    echo "Kunne ikke lave .venv eller installere pytest (netværk eller proxy?). Mappen $target er fjernet igen, så du kan køre scriptet igen – sig til instruktøren."
    exit 1
fi

echo '3/4 Gør projektet til et Git-repository og sætter tagget "start" på udgangspunktet'
git init --quiet
git add .
git commit --quiet -m "Udgangspunkt"
git tag start

echo "4/4 Kører testene"
.venv/bin/python -m pytest -q

echo
echo "Klar. Projektet ligger i $target, og tagget start markerer udgangspunktet."
echo "Aktivér environmentet i din terminal, før du starter claude:"
echo "    cd \"$target\""
echo "    source .venv/bin/activate"
