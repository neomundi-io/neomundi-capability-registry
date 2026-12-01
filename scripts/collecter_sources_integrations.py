"""Collecter les artefacts SOURCES de la matrice des topologies.

## 🔴 Pourquoi une copie, et pas un lien vif

Le depot `neomundi-io/neomundi-integrations` est **prive**, et l organisation
ne porte aucun secret inter-depots : la CI de CE depot ne peut PAS le joindre.
C est exactement la limite que `registre-capacites/PROVENANCE.json` de la
couche 4 nomme pour le registre, et elle vaut ici sans changement.

Donc : **copie, empreinte, provenance, reconciliation humaine outillee.** La
derive est possible, et elle est NOMMEE plutot que supposee absente.

## ⚠ Deux sortes de copie, et elles n etablissent PAS la meme chose

| sorte | ce qui est copie | ce qu elle etablit |
|---|---|---|
| `copie_a_l_octet` | les `evidence/*.json` **tels quels** | les octets sont ceux du commit cite |
| `transcription_json` | `INTEGRATION.yaml` **relu en JSON** | une LECTURE du manifeste, a la date dite |

🔴 **La porte de la matrice ne resout QUE contre les copies a l octet.** Une
transcription est une lecture : elle ne peut pas temoigner d une execution.
L empreinte du YAML d origine est tout de meme consignee, pour que la derive
du manifeste se voie.

## 🔴 Et pourquoi ce script n est PAS dans la CI

Il lit du YAML, donc il importe `yaml`. Le paquet de ce depot n a **aucune
dependance d execution**, et un test l interdit. Le collecteur est un outil
d operateur ; le chargeur et la CI ne lisent que du JSON.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

RACINE = Path(__file__).resolve().parents[1]
SOURCES = RACINE / "sources"

#: Le depot source, et il est PRIVE.
DEPOT = "neomundi-io/neomundi-integrations"


def _empreinte(octets: bytes) -> str:
    return hashlib.sha256(octets).hexdigest()


def _ecrire(cible: Path, texte: str) -> None:
    """Ecrire en LF explicite.

    🔴 `EVPACK-015` : le `core.autocrlf` d un poste a deja reecrit un registre
    entier, et un artefact porteur d empreinte ne survit pas a une conversion
    de fin de ligne -- son sha256 change SANS que rien ne rougisse.
    """
    cible.parent.mkdir(parents=True, exist_ok=True)
    with cible.open("w", encoding="utf-8", newline="\n") as flux:
        flux.write(texte)


def _commit(depot: Path) -> str:
    sortie = subprocess.run(
        ["git", "-C", str(depot), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
    )
    return sortie.stdout.strip()


def collecter(depot: Path) -> dict[str, Any]:
    """Copier manifestes et preuves, et rendre la fiche de provenance."""
    import yaml  # importe ICI : le paquet n en depend pas

    commit = _commit(depot)
    manifestes: list[dict[str, Any]] = []
    preuves: list[dict[str, Any]] = []

    for dossier in sorted((depot / "integrations").iterdir()):
        if not (dossier / "INTEGRATION.yaml").is_file():
            continue
        slug = dossier.name

        brut = (dossier / "INTEGRATION.yaml").read_bytes()
        donnees = yaml.safe_load(brut.decode("utf-8"))
        # ⚠ `default=str` : une date YAML devient une date Python, et elle doit
        # voyager en texte. Sans cela la transcription echouerait a l ecriture,
        # et l echec se lirait comme un manifeste fautif.
        texte = json.dumps(donnees, ensure_ascii=False, indent=1, sort_keys=True, default=str)
        nom = f"manifestes/{slug}.manifeste.json"
        _ecrire(SOURCES / nom, texte + "\n")
        copie = (SOURCES / nom).read_bytes()
        manifestes.append(
            {
                "fichier": nom,
                "sorte": "transcription_json",
                "chemin_source": f"integrations/{slug}/INTEGRATION.yaml",
                "sha256_source_yaml": _empreinte(brut),
                "octets_source_yaml": len(brut),
                "sha256": _empreinte(copie),
                "octets": len(copie),
                "etablit": "une LECTURE du manifeste a la date de collecte",
                "n_etablit_pas": "aucune execution. Une transcription ne temoigne de rien.",
            }
        )

        for preuve in sorted((dossier / "evidence").glob("*.json")):
            octets = preuve.read_bytes()
            nom = f"preuves/{slug}.{preuve.name}"
            (SOURCES / nom).parent.mkdir(parents=True, exist_ok=True)
            (SOURCES / nom).write_bytes(octets)
            preuves.append(
                {
                    "fichier": nom,
                    "sorte": "copie_a_l_octet",
                    "chemin_source": f"integrations/{slug}/evidence/{preuve.name}",
                    "sha256": _empreinte(octets),
                    "octets": len(octets),
                    "etablit": "les octets sont ceux du commit cite",
                    "n_etablit_pas": (
                        "que la campagne soit reproductible, ni que le releve "
                        "soit un echantillon"
                    ),
                }
            )

    return {
        "document": "provenance-des-sources-de-la-matrice-des-topologies",
        "schema_version": 1,
        "copie_le": "2026-12-01",
        "pourquoi": (
            "La matrice des topologies ne REDIT pas les faits des integrations : elle "
            "les CITE. Chaque topologie qualifiee E2 resout contre une copie a l octet "
            "du releve de qualification, et la porte refuse le chargement sinon. 🔴 Sans "
            "ces copies, la matrice serait de la prose."
        ),
        "source": {
            "depot": DEPOT,
            "visibilite": "prive",
            "ref": "main",
            "commit": commit,
        },
        "ou_la_porte_est_tenue": (
            "ICI, et une seule fois : le chargeur des topologies resout chaque phase "
            "citee contre les `records` de la copie a l octet. 🔴 Contrairement au "
            "registre des capacites, la porte NE PEUT PAS etre tenue a la source : "
            "`neomundi-integrations` ne connait pas la matrice."
        ),
        "limites": [
            "🔴 Ceci est une COPIE, pas un lien vif. Le depot source est PRIVE et "
            "l organisation ne porte aucun secret inter-depots : la CI de ce depot ne "
            "peut PAS le joindre. La derive est donc possible, et elle est NOMMEE ici.",
            "🔴 Ce que ces copies n etablissent PAS : que le commit cite soit encore la "
            "tete du depot source. La reconciliation est une operation HUMAINE, outillee "
            "par ce script.",
            "⚠ Une `transcription_json` est une LECTURE du manifeste, pas ses octets. "
            "L empreinte du YAML d origine est consignee pour que sa derive se voie, "
            "mais la porte de la matrice ne resout jamais contre une transcription.",
        ],
        "manifestes": manifestes,
        "preuves": preuves,
    }


def principal() -> int:
    analyseur = argparse.ArgumentParser(description="collecteur des sources de la matrice")
    analyseur.add_argument(
        "--depot",
        type=Path,
        help="chemin local du clone de neomundi-integrations",
    )
    analyseur.add_argument(
        "--verifier",
        action="store_true",
        help="ne rien ecrire : confronter les empreintes declarees aux octets presents",
    )
    arguments = analyseur.parse_args()

    fiche_sur_disque = SOURCES / "PROVENANCE.json"

    if arguments.verifier:
        fiche = json.loads(fiche_sur_disque.read_text(encoding="utf-8"))
        ecarts: list[str] = []
        for artefact in (*fiche["manifestes"], *fiche["preuves"]):
            cible = SOURCES / artefact["fichier"]
            if not cible.is_file():
                ecarts.append(f"{artefact['fichier']} : absent")
                continue
            octets = cible.read_bytes()
            if _empreinte(octets) != artefact["sha256"]:
                ecarts.append(f"{artefact['fichier']} : empreinte differente")
            if len(octets) != artefact["octets"]:
                ecarts.append(
                    f"{artefact['fichier']} : {len(octets)} octets, "
                    f"la provenance en declare {artefact['octets']}"
                )
        if ecarts:
            print("ECARTS :")
            for ecart in ecarts:
                print(" -", ecart)
            return 1
        print(
            f"sources verifiees : {len(fiche['manifestes'])} manifestes, "
            f"{len(fiche['preuves'])} preuves"
        )
        return 0

    if arguments.depot is None:
        analyseur.error("--depot est requis pour une collecte")
    fiche = collecter(arguments.depot)
    _ecrire(fiche_sur_disque, json.dumps(fiche, ensure_ascii=False, indent=1) + "\n")
    print(f"collecte : {len(fiche['manifestes'])} manifestes, {len(fiche['preuves'])} preuves")
    print("commit source :", fiche["source"]["commit"])
    return 0


if __name__ == "__main__":
    sys.exit(principal())
