"""Lire, dans NOTRE provenance, les empreintes de temoin de contrat a confronter.

## 🔴 Ce que ce script est, et surtout ce qu il n est PAS

Il **lit une donnee de ce depot** et l imprime sous la forme attendue par le
verificateur distribue de l autorite : `NOM=SHA256`, une ligne par temoin.

🔴 **Il ne compare rien, ne refuse rien, et ne porte aucune politique.** La
politique de refus -- autorite substituee, empreinte malformee, perimetre vide,
sujet non couvert -- vit dans **un seul** endroit : le verificateur de
`neomundi-evidence-dossiers`, distribue avec la declaration dans le meme
artefact OCI. L ecrire ici serait la dupliquer, et elle divergerait au premier
correctif.

Ce script existe pour une raison etroite : la **forme** de
`temoins/PROVENANCE.json` est propre a ce depot, et personne d autre n a a la
connaitre.

## 🔴 Un perimetre vide n est pas un accord

Si aucun temoin de contrat n est declare, le script **refuse** -- code `3`. Un
appelant qui recevrait zero ligne construirait un appel sans `--attendu`, et le
verificateur rendrait un usage incorrect : le diagnostic serait juste mais
illisible. C est le defaut `0/0 accounted for`, et il a deja ete rencontre
trois fois dans ce chantier.

## Usage

    python scripts/attendus_contrats.py
    python scripts/attendus_contrats.py --motif dossier-1.schema.json

Codes de sortie :

| code | sens |
|---|---|
| `0` | au moins un attendu, imprime sur la sortie standard |
| `3` | aucun attendu, ou provenance illisible -- **NON TESTE**, jamais un accord |
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

RACINE = Path(__file__).resolve().parents[1]
PROVENANCE = RACINE / "temoins" / "PROVENANCE.json"

CODE_OK = 0
CODE_NON_TESTE = 3


def attendus(motif: str) -> list[str]:
    """Les lignes `NOM=SHA256` des temoins dont le fichier se termine par `motif`."""
    provenance = json.loads(PROVENANCE.read_text(encoding="utf-8"))
    lignes: list[str] = []
    for source in provenance.get("sources", []):
        for artefact in source.get("artefacts", []):
            fichier = str(artefact.get("fichier", ""))
            if not fichier.endswith(motif):
                continue
            nom = artefact.get("chemin_source")
            empreinte = artefact.get("sha256")
            if not nom or not isinstance(empreinte, str) or len(empreinte) != 64:
                # 🔴 On n imprime pas une ligne qu on sait illisible : le
                # verificateur la refuserait, mais le diagnostic pointerait
                # l amont alors que le defaut est ici.
                print(
                    f"REFUS -- temoin {fichier!r} : chemin_source ou sha256 absent ou "
                    "malforme dans NOTRE provenance",
                    file=sys.stderr,
                )
                continue
            lignes.append(f"{nom}={empreinte}")
    return lignes


def main(argv: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(description=__doc__)
    analyseur.add_argument(
        "--motif",
        default="dossier-1.schema.json",
        help="suffixe du nom de fichier du temoin a confronter",
    )
    arguments = analyseur.parse_args(argv)

    # 🔴 UN SEUL CHEMIN pour « la provenance ne se lit pas ». Une version
    # anterieure testait aussi `PROVENANCE.is_file()` AVANT d essayer : deux
    # chemins pour un meme resultat, et une mutation l a montre -- desarmer
    # l un ne changeait rien, parce que l autre rattrapait. Un garde que rien
    # ne distingue n est pas un garde, c est du bruit.
    #
    # `FileNotFoundError` derive d `OSError` : l absence est deja couverte.
    try:
        lignes = attendus(arguments.motif)
    except (OSError, json.JSONDecodeError) as erreur:
        print(f"NON TESTE -- provenance illisible : {erreur}", file=sys.stderr)
        return CODE_NON_TESTE

    if not lignes:
        print(
            f"REFUS -- aucun temoin de contrat correspondant a {arguments.motif!r} : "
            "un perimetre vide n est pas un accord",
            file=sys.stderr,
        )
        return CODE_NON_TESTE

    for ligne in lignes:
        print(ligne)
    return CODE_OK


if __name__ == "__main__":
    sys.exit(main())
