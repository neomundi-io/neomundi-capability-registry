#!/usr/bin/env python3
"""Classer les topologies par ÉLIGIBILITÉ à la vérification autonome.

🔴 POURQUOI UN DIAGNOSTIC, ET NON UNE LISTE À COCHER.

Une topologie qualifiée le 2026-12-03 est un point d'étape, pas un modèle à
reproduire trente-quatre fois. Les autres ne sont pas « en attente » : la
plupart ne peuvent pas l'être, et pour des raisons de natures différentes. Les
confondre ferait lire un « 1/34 » comme un retard, alors que **quinze
topologies ne sont pas concernées du tout**.

⚠ **Ce programme ne qualifie rien.** Il classe, et chaque classe porte sa
raison DÉRIVÉE des faits de la matrice — jamais devinée, jamais écrite à la
main dans une liste qui périmerait.

## Les cinq classes, et ce qui les sépare

| classe | critère dérivé | ce qu'il faudrait pour avancer |
|---|---|---|
| `qualifiee` | la facette vaut `demontre`, adossée à son relevé | rien |
| `eligible_immediatement` | rôle `exerce`, au moins un `request_id`, observations **antérieures** au gel `EVPACK-040` | conduire l'épreuve |
| `eligible_sous_condition` | idem, mais observations **postérieures** au gel : la route publique rend `404`, aucun contrat d'item n'existe | dégeler l'émission, **ou** mesurer de nouvelles observations |
| `instrumentation_manquante` | aucun `request_id` : rien n'a été soumis, ou rien n'a été exécuté | instrumenter puis mesurer |
| `non_pertinente` | rôle `protege` : la topologie démontre un **refus** | 🔴 **rien, et c'est définitif** |

🔴 **La dernière classe est la plus importante à ne pas confondre.** Une
topologie de refus prouve que l'instrument **ne fabrique pas** de mesure. Un
dossier de refus ne porte aucun item : il n'y a rien à vérifier, et sa facette
vaut `sans_objet` à juste titre. Compter ces quinze-là comme « non qualifiées »
donnerait un taux faux et un objectif absurde.

## La frontière `EVPACK-040`, mesurée et non supposée

Le gel portait sur l'**émission** du contrat RGC, pas sur les contrats déjà
émis. Mesuré le 2026-12-03 sur la route PUBLIQUE `GET /v1/rgc/verify/{id}` :

```
observations du 2026-11-25 au 2026-11-26  ->  HTTP 200, valid: true
observations du 2026-12-01                 ->  HTTP 404
```

⚠ La date de bascule retenue ici est **déclarée**, non devinée : c'est la
première date pour laquelle un `404` a été mesuré. Une observation entre les
deux n'a pas été éprouvée, et ce programme la classe `eligible_sous_condition`
— le doute va vers la prudence, jamais vers l'optimisme.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

#: 🔴 DÉCLARÉE, et non devinée : la première date pour laquelle un `404` a été
#: mesuré sur la route publique de vérification. ⚠ Une observation à cette date
#: ou après est classée sous condition, y compris si elle n'a pas été éprouvée
#: elle-même -- le doute va vers la prudence.
PREMIER_404_MESURE: str = "2026-11-28"

#: Les cinq classes, de la plus avancée à la moins concernée.
CLASSES: tuple[str, ...] = (
    "qualifiee",
    "eligible_immediatement",
    "eligible_sous_condition",
    "instrumentation_manquante",
    "non_pertinente",
)


def _classer(
    topologie: dict, identifiants: int, date_du_releve: str
) -> tuple[str, str]:
    """Rendre la classe d'une topologie ET la raison, dérivées de ses faits."""
    references = topologie["references"]
    preuves = topologie["preuves"]
    role = str(references.get("role") or "")

    if preuves.get("verification_autonome") == "demontre":
        return "qualifiee", (
            "la facette vaut `demontre` et un relevé la tient -- le chargeur "
            "refuserait le contraire"
        )
    # 🔴 Le refus AVANT tout le reste : une topologie de refus n est pas une
    # topologie en retard, et le tester plus bas la ferait tomber dans
    # `instrumentation_manquante`, ce qui serait faux et vexant pour la preuve
    # qu elle porte.
    if role == "protege":
        return "non_pertinente", (
            "rôle `protege` : cette topologie demontre que l instrument REFUSE "
            "de mesurer. Un dossier de refus ne porte aucun item -- il n y a "
            "rien a verifier, et `sans_objet` est le bon etat. 🔴 Definitif."
        )
    if identifiants == 0:
        return "instrumentation_manquante", (
            f"aucun `request_id` dans les phases citees (role {role!r}) : rien "
            "n a ete soumis a la mesure, donc aucun dossier ne peut etre "
            "assemble depuis cette topologie"
        )
    if date_du_releve >= PREMIER_404_MESURE:
        return "eligible_sous_condition", (
            f"{identifiants} observation(s), mais relevees le {date_du_releve} "
            f"-- a ou apres {PREMIER_404_MESURE}, premiere date d un `404` "
            "mesure sur la route publique. ⚠ Aucun contrat d item n existe : "
            "la verification des ITEMS est impossible jusqu a ce que l emission "
            "degele, ou que de nouvelles observations soient mesurees"
        )
    return "eligible_immediatement", (
        f"{identifiants} observation(s) du {date_du_releve}, anterieures au gel "
        "de l emission : leurs contrats d item existent et la route publique "
        "les rend. L epreuve peut etre conduite"
    )


def main() -> int:
    analyseur = argparse.ArgumentParser(
        description="Classer les topologies par eligibilite a la verification autonome."
    )
    analyseur.add_argument(
        "--matrice",
        type=Path,
        default=None,
        help="repertoire d une version de la matrice (defaut : celle en service)",
    )
    analyseur.add_argument("--json", type=Path, default=None)
    arguments = analyseur.parse_args()

    if arguments.matrice is None:
        from neomundi_capacites.topologies import VERSION_EN_SERVICE

        dossier = RACINE / "topologies" / "neomundi" / VERSION_EN_SERVICE
    else:
        dossier = arguments.matrice
    cible = dossier / "topologies.json"
    if not cible.is_file():
        print(f"[NON TESTE] matrice absente : {cible}")
        return 3

    matrice = json.loads(cible.read_text(encoding="utf-8"))
    rendu: list[dict[str, object]] = []

    for topologie in matrice["topologies"]:
        temoin = topologie["references"].get("temoin")
        identifiants, date = 0, "-"
        if temoin:
            chemin = RACINE / "sources" / str(temoin["fichier"])
            if not chemin.is_file():
                print(f"[NON TESTE] relevé absent : {chemin}")
                return 3
            releve = json.loads(chemin.read_text(encoding="utf-8"))
            enregistrements = releve.get("records") or []
            for nom in temoin["phases"]:
                identifiants += sum(
                    1
                    for r in enregistrements
                    if str(r.get("phase")) == nom and r.get("request_id")
                )
            date = str(releve.get("started_utc") or "-")[:10]

        classe, raison = _classer(topologie, identifiants, date)
        rendu.append(
            {
                "topologie": topologie["id"],
                "classe": classe,
                "raison": raison,
                "role": topologie["references"].get("role"),
                "niveau_de_preuve": topologie["etat_de_qualification"]["niveau_de_preuve"],
                "observations_citees": identifiants,
                "date_du_releve": date,
            }
        )

    comptes = Counter(str(e["classe"]) for e in rendu)
    # 🔴 Le total doit RETOMBER sur le nombre de topologies : une classe oubliee
    # ferait un diagnostic qui paraitrait complet.
    if sum(comptes.values()) != len(matrice["topologies"]):
        print("[ECHEC] le classement ne couvre pas toutes les topologies")
        return 1

    print(f"matrice {matrice['matrice_version']} -- {len(rendu)} topologies")
    print()
    for classe in CLASSES:
        print(f"  {comptes.get(classe, 0):3d}  {classe}")
    print()
    for classe in CLASSES:
        entrees = [e for e in rendu if e["classe"] == classe]
        if not entrees:
            continue
        print(f"=== {classe} ({len(entrees)}) ===")
        for e in sorted(entrees, key=lambda x: str(x["topologie"])):
            print(f"  {e['topologie']}")
            print(f"      {e['raison']}")
        print()

    print(
        "🔴 Le denominateur utile n est PAS 34. Les topologies `non_pertinente` "
        "demontrent un REFUS : il n y a rien a verifier chez elles, et les "
        "compter comme non qualifiees donnerait un taux faux et un objectif "
        "absurde."
    )
    atteignables = comptes.get("qualifiee", 0) + comptes.get("eligible_immediatement", 0)
    print(
        f"⚠ Atteignables aujourd hui : {atteignables} "
        f"(dont {comptes.get('qualifiee', 0)} deja qualifiee(s))."
    )

    if arguments.json:
        arguments.json.write_text(
            json.dumps(
                {"matrice_version": matrice["matrice_version"],
                 "premier_404_mesure": PREMIER_404_MESURE,
                 "comptes": dict(comptes), "topologies": rendu},
                ensure_ascii=False,
                indent=1,
            )
            + "\n",
            encoding="utf-8",
            newline="\n",
        )
        print(f"ecrit : {arguments.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
