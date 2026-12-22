#!/usr/bin/env python3
"""Vérifie que les fichiers communs d'un plugin sont identiques à ceux de ce dossier.

Usage : python verifier.py <dossier du plugin>
Seules les lignes « namespace » et « using static » peuvent changer d'un plugin à l'autre.
Pour modifier un fichier commun : le changer ici d'abord, puis le copier dans tous les plugins.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Ces fichiers doivent être présents dans tous les plugins.
REQUIRED = ("Theme.cs", "Tip.cs", "SettingsPanel.cs", "Common.cs")
# Le chat n'est pas un HUD : il relie les mêmes réglages, mais avec les siens.
EXCEPTIONS = {("BetterChat", "SharedLook.cs")}


def content(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    return [line.rstrip() for line in lines if not line.startswith(("namespace ", "using static "))]


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    skipped = {"bin", "obj", "Tests", ".git"}
    errors = []
    for reference in sorted(HERE.glob("*.cs")):
        copies = [p for p in root.rglob(reference.name) if not skipped & set(p.relative_to(root).parts)]
        if not copies and reference.name in REQUIRED:
            errors.append(f"{reference.name} : absent")
        for copy in copies:
            if (copy.relative_to(root).parts[0], reference.name) in EXCEPTIONS:
                continue
            mine, theirs = content(copy), content(reference)
            if mine == theirs:
                print(f"{reference.name} : identique")
                continue
            line = next((i for i, (a, b) in enumerate(zip(mine, theirs)) if a != b), min(len(mine), len(theirs)))
            errors.append(f"{reference.name} : différent de la référence, à partir de : {(mine + [''])[line].strip()[:100]}")
    for error in errors:
        print(f"::error::{error}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
