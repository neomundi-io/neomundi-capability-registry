"""Collecter les TEMOINS des capacites NeoMundi, sur TOUS les composants.

## 🔴 Pourquoi des temoins copies, et pas des references

La porte de ce registre est : **aucune capacite comptabilisee sans temoin
resolvable**. Une porte declarative ne tient pas -- si un temoin n etait qu une
chaine (« depot X, commit Y, chemin Z »), rien ici ne pourrait verifier qu il
resout, et le registre compterait des capacites dont le temoin a disparu.

Les temoins sont donc **copies ou indexes**, avec leur empreinte, et le
chargeur **refuse** une capacite dont un temoin ne resout pas.

## Trois sortes de temoin, et ce que chacune peut dire

| sorte | ce qu elle etablit | ce qu elle n etablit JAMAIS |
|---|---|---|
| **contrat servi** | la surface existe au contrat que l API SERT | qu une observation la renseigne |
| **cas de conformite** | un comportement est specifie et outille | que le paquet DISTRIBUE le passe |
| **index de tests** | une propriete est nommee et surveillee | que le test soit VERT |

🔴 Il n existe PAS de sorte « document ». Un document qui affirme une capacite
n en est pas le temoin : c est `EVPACK-028`, ou un module affirmait son
independance dans sa propre documentation sans l avoir.

## Pourquoi un INDEX de tests et non un rapport d execution

Un nom de test etablit qu une propriete est **nommee et surveillee**. Qu elle
PASSE est un fait d execution, qui vit dans un run de CI du depot concerne.

⚠ « La propriete est testee » et « le test est vert » ne sont pas la meme
affirmation, et les confondre ferait passer une intention pour un resultat.

## Usage

    python scripts/collecter_temoins.py \\
        --depot api=/chemin/vers/backend \\
        --depot dossiers=/chemin/vers/neomundi-evidence-dossiers \\
        --contrat dossiers:schemas/_rgc-0.1.0.servi.json=rgc-0.1.0.servi.json \\
        --conformite evidence_public:conformance/expected/

Codes de sortie :

| code | sens |
|---|---|
| `0` | temoins collectes |
| `3` | une source est illisible -- **NON TESTE**, et ce n est pas un accord |
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    # 🔴 COV-001 : la console Windows est en cp1252 et les emoji la font lever.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

RACINE = Path(__file__).resolve().parents[1]
TEMOINS = RACINE / "temoins"

#: Fichiers reconnus comme portant des cas de test, et le motif qui en extrait
#: les noms. ⚠ Deux familles de langage, deux conventions : les ignorer
#: laisserait le registre aveugle a tout composant non-Python -- le serveur MCP
#: en porte deux cent quatre-vingt-neuf.
#: ⚠ QUATRE conventions, et deux ont ete trouvees en se cognant dedans.
#:
#: 🔴 Chaque fois, l outil ne rendait pas une erreur : il rendait **moins de
#: temoins**, en silence. C est le defaut le plus dangereux d un collecteur,
#: parce qu un registre qui manque de temoins paraît simplement plus modeste.
#:
#: | composant | convention | trouvee comment |
#: |---|---|---|
#: | la plupart | `def test_*` | attendue |
#: | serveur MCP | `test(...)` / `it(...)` | prevue -- 289 cas |
#: | `evidence-public` | `def cas_*` | 30 fichiers `test_*.py` et **zero** `def test_` |
#: | `evidence-gateway` | `def controle_*` | 13 fichiers, **3** cas vus au premier jet |
#: | verificateur Rust | `#[test] fn` | hors des deux familles precedentes |
#:
#: 🔴 **Et un CINQUIEME angle mort, mesure le 2026-12-01 : `async def`.** Le
#: motif Python ne reconnaissait que `def test_*`. Mesure sur
#: `neomundi-integrations` : l index portait **7** cas pour `agent-framework`
#: alors que le fichier en contient **21**, dont **14** en `async def test_`.
#:
#: ⚠ Le collecteur ne rendait pas une erreur : il rendait **moins de temoins**,
#: en silence -- le defaut le plus dangereux d un collecteur, parce qu un index
#: qui manque de cas **parait simplement plus modeste**.
#:
#: 🔴 Les index deja collectes NE SONT PAS recollectes par cette correction :
#: une recollecte exige les dix depots en local, et en lancer une sans les
#: avoir tous **viderait** les index des depots absents. La correction prend
#: effet a la prochaine collecte complete.
MOTIFS_DE_TEST: tuple[tuple[str, str], ...] = (
    (
        r".*(?:^|/)(?:test_[A-Za-z0-9_]+|planchers)\.py$",
        r"^\s*(?:async )?def ((?:test|cas|controle)_[A-Za-z0-9_]+)\(",
    ),
    # ⚠ `node_modules` est EXCLU explicitement : le depot du Control Tower
    # en suit 19 881 fichiers (c est `EVPACK-011`, ouvert), et les indexer
    # noierait ses six vrais cas de test sous les tests de ses dependances.
    (
        r"(?!node_modules/).*\.(?:test|spec)\.(?:mjs|mts|js|jsx|ts|tsx)$",
        r"^\s*(?:test|it)\(\s*[\"'`](.{3,200}?)[\"'`]",
    ),
    (
        r".*(?:^|/)tests?/.*\.rs$",
        r"#\[(?:test|tokio::test)\][\s\S]{0,80}?fn ([A-Za-z0-9_]+)\s*\(",
    ),
)


class CollecteRefusee(Exception):
    """Une source est illisible. Ce n est pas un accord."""


def _git(depot: Path, *arguments: str) -> bytes | None:
    try:
        acheve = subprocess.run(
            ["git", "-C", str(depot), *arguments], capture_output=True, check=False
        )
    except OSError:
        return None
    return acheve.stdout if acheve.returncode == 0 else None


def _empreinte(octets: bytes) -> str:
    return hashlib.sha256(octets).hexdigest()


def _commit(depot: Path, ref: str) -> str:
    sortie = _git(depot, "rev-parse", ref)
    if sortie is None:
        msg = f"{depot} : {ref} ne resout pas. Ce n est PAS un accord."
        raise CollecteRefusee(msg)
    return sortie.decode().strip()


def _arbre(depot: Path, ref: str) -> list[str]:
    liste = _git(depot, "ls-tree", "-r", "--name-only", ref)
    if liste is None:
        msg = f"arbre illisible a {ref} dans {depot}"
        raise CollecteRefusee(msg)
    return liste.decode("utf-8").splitlines()


def _index_de_tests(depot: Path, ref: str, nom: str) -> dict[str, Any]:
    """Les noms des cas de test d un depot, toutes familles de langage."""
    cas: list[dict[str, str]] = []
    fichiers: list[str] = []
    for chemin in sorted(_arbre(depot, ref)):
        for motif_fichier, motif_cas in MOTIFS_DE_TEST:
            if not re.fullmatch(motif_fichier, chemin):
                continue
            octets = _git(depot, "show", f"{ref}:{chemin}")
            if octets is None:  # pragma: no cover - l arbre vient de le lister
                continue
            texte = octets.decode("utf-8", errors="replace")
            trouves = re.findall(motif_cas, texte, re.M)
            if trouves:
                fichiers.append(chemin)
            cas.extend({"fichier": chemin, "nom": t} for t in trouves)
            break

    # 🔴 Zero cas n est pas une erreur de l outil : c est un FAIT a declarer.
    # Lever ici obligerait a retirer le composant de la collecte, et il
    # disparaitrait alors silencieusement du registre. L index sort donc vide,
    # avec sa raison -- et aucune capacite ne pourra citer un temoin de test
    # sur ce composant, ce qui est exactement correct.
    raison = (
        None
        if cas
        else (
            "aucun cas apparie par les quatre conventions reconnues "
            "(`def test_*`, `def cas_*`, `def controle_*`, `test(...)`, `#[test] fn`). Le composant "
            "peut porter des tests ecrits autrement : l absence est une lacune "
            "de l OUTIL, pas une preuve que le composant n est pas teste."
        )
    )

    return {
        "document": "index-des-tests",
        "schema_version": 1,
        "composant": nom,
        "raison_de_l_absence": raison,
        "ce_que_ce_fichier_est": (
            "Les NOMS des cas de test du composant, par fichier. Un nom etablit "
            "qu une propriete est nommee et surveillee ; qu elle PASSE est un "
            "fait d execution, qui vit dans un run de CI du depot concerne."
        ),
        "nombre_de_fichiers": len(fichiers),
        "nombre_de_cas": len(cas),
        "cas": cas,
    }


def _index_de_conformite(depot: Path, ref: str, prefixe: str) -> dict[str, Any]:
    """L index des cas de conformite : identifiant, famille, verdict attendu.

    🔴 Un INDEX, pas une copie des fixtures. Les archives d epreuve pesent des
    dizaines de mega-octets et appartiennent au depot du verificateur ; les
    recopier ici en ferait une seconde source qui divergerait.
    """
    chemins = sorted(
        n for n in _arbre(depot, ref) if n.startswith(prefixe) and n.endswith(".json")
    )
    if not chemins:
        msg = f"aucun attendu de conformite sous {prefixe} a {ref}"
        raise CollecteRefusee(msg)

    cas: list[dict[str, Any]] = []
    versions: set[str] = set()
    for chemin in chemins:
        octets = _git(depot, "show", f"{ref}:{chemin}")
        if octets is None:  # pragma: no cover
            continue
        attendu = json.loads(octets.decode("utf-8"))
        versions.add(str(attendu.get("corpus_version")))
        cas.append(
            {
                "id": str(attendu["id"]),
                "famille": str(attendu.get("family") or ""),
                "verdict_attendu": str((attendu.get("expected") or {}).get("verdict")),
                "code_attendu": (attendu.get("expected") or {}).get("exit_code"),
                "niveau_atteste": (attendu.get("expected") or {}).get("attested_level"),
                "chemin_source": chemin,
                "sha256_attendu": _empreinte(octets),
            }
        )

    return {
        "document": "index-des-cas-de-conformite",
        "schema_version": 1,
        "ce_que_ce_fichier_est": (
            "Un INDEX des cas de conformite du verificateur : identifiant, "
            "famille, verdict et codes attendus. Ce n est PAS une copie des "
            "archives d epreuve."
        ),
        "corpus_versions": sorted(versions),
        "nombre_de_cas": len(cas),
        "cas": cas,
    }


def _ecrire(chemin: Path, charge: dict[str, Any]) -> bytes:
    octets = (
        json.dumps(charge, ensure_ascii=False, indent=2, sort_keys=False) + "\n"
    ).encode("utf-8")
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_bytes(octets)
    return octets


def collecter(
    depots: dict[str, Path],
    contrats: list[tuple[str, str, str]],
    conformites: list[tuple[str, str]],
    ref: str,
) -> dict[str, Any]:
    sources: list[dict[str, Any]] = []
    commits = {nom: _commit(chemin, ref) for nom, chemin in depots.items()}

    # 1. Les contrats SERVIS, copies a l octet.
    artefacts_contrats: list[dict[str, Any]] = []
    for composant, chemin_source, nom_cible in contrats:
        octets = _git(depots[composant], "show", f"{ref}:{chemin_source}")
        if octets is None:
            msg = f"{chemin_source} illisible a {ref} dans {composant}"
            raise CollecteRefusee(msg)
        (TEMOINS / "contrats" / nom_cible).write_bytes(octets)
        artefactspec = {
            "fichier": f"contrats/{nom_cible}",
            "composant": composant,
            "chemin_source": chemin_source,
            "octets": len(octets),
            "sha256": _empreinte(octets),
        }
        artefacts_contrats.append(artefactspec)
    if artefacts_contrats:
        sources.append(
            {
                "role": "contrats_servis",
                "ref": ref,
                "commits": {
                    c: commits[c] for c in {a["composant"] for a in artefacts_contrats}
                },
                "artefacts": artefacts_contrats,
            }
        )

    # 2. Les index de conformite.
    for composant, prefixe in conformites:
        index = _index_de_conformite(depots[composant], ref, prefixe)
        nom = f"index/conformite-{composant}.json"
        octets = _ecrire(TEMOINS / nom, index)
        sources.append(
            {
                "role": "index_de_conformite",
                "composant": composant,
                "ref": ref,
                "commit": commits[composant],
                "artefacts": [
                    {
                        "fichier": nom,
                        "chemin_source": prefixe,
                        "octets": len(octets),
                        "sha256": _empreinte(octets),
                        "nombre_de_cas": index["nombre_de_cas"],
                    }
                ],
            }
        )

    # 3. Les index de tests, un par composant.
    artefacts_tests: list[dict[str, Any]] = []
    for composant, chemin in depots.items():
        index = _index_de_tests(chemin, ref, composant)
        nom = f"index/tests-{composant}.json"
        octets = _ecrire(TEMOINS / nom, index)
        artefacts_tests.append(
            {
                "fichier": nom,
                "composant": composant,
                "commit": commits[composant],
                "octets": len(octets),
                "sha256": _empreinte(octets),
                "nombre_de_fichiers": index["nombre_de_fichiers"],
                "nombre_de_cas": index["nombre_de_cas"],
            }
        )
    sources.append(
        {
            "role": "index_des_tests",
            "ref": ref,
            "commits": commits,
            "artefacts": artefacts_tests,
        }
    )

    return {
        "document": "provenance-des-temoins",
        "schema_version": 1,
        "collecte_le": "2026-12-01",
        "pourquoi": (
            "La porte de ce registre est : aucune capacite comptabilisee sans "
            "temoin resolvable. Une porte declarative ne tient pas. Ces "
            "artefacts sont donc copies ou indexes, et le chargeur REFUSE une "
            "capacite dont un temoin ne resout pas."
        ),
        "depots": {nom: {"chemin_local": str(c)} for nom, c in depots.items()},
        "sources": sources,
        "limites": [
            "🔴 Ce sont des COPIES et des INDEX, pas des liens vifs. Les depots "
            "sources sont PRIVES et l organisation ne porte aucun secret "
            "inter-depots : la CI de ce depot ne peut PAS les joindre. La derive "
            "est donc possible, et elle est NOMMEE ici au lieu d etre supposee "
            "absente.",
            "🔴 « servi » n est pas « publie ». Un contrat publie dans un depot "
            "peut differer de celui que l API rend -- c est `EVPACK-007`, "
            "ouvert.",
            "⚠ Un index de tests etablit qu une propriete est NOMMEE et "
            "surveillee. Qu elle PASSE est un fait d execution. « La propriete "
            "est testee » et « le test est vert » ne sont pas la meme "
            "affirmation.",
            "⚠ L extraction des noms de cas suit deux conventions de langage -- "
            "`def test_*` et `test(...)`/`it(...)`. Un composant ecrit dans une "
            "troisieme convention serait INVISIBLE a cet index, et sa capacite "
            "sortirait sans temoin de test. L absence serait alors une lacune de "
            "l outil, pas du composant.",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(description="Collecter les temoins")
    analyseur.add_argument(
        "--depot", action="append", default=[], metavar="nom=chemin", required=True
    )
    analyseur.add_argument(
        "--contrat", action="append", default=[],
        metavar="composant:chemin=cible",
    )
    analyseur.add_argument(
        "--conformite", action="append", default=[], metavar="composant:prefixe"
    )
    analyseur.add_argument("--ref", default="origin/main")
    arguments = analyseur.parse_args(argv)

    depots = {}
    for specification in arguments.depot:
        nom, _, chemin = specification.partition("=")
        depots[nom] = Path(chemin)

    contrats = []
    for specification in arguments.contrat:
        composant, _, reste = specification.partition(":")
        chemin, _, cible = reste.partition("=")
        contrats.append((composant, chemin, cible))

    conformites = []
    for specification in arguments.conformite:
        composant, _, prefixe = specification.partition(":")
        conformites.append((composant, prefixe))

    try:
        provenance = collecter(depots, contrats, conformites, arguments.ref)
    except CollecteRefusee as refus:
        print(f"[REFUS] {refus}")
        return 3

    _ecrire(TEMOINS / "PROVENANCE.json", provenance)
    print(f"[ECRIT] {TEMOINS / 'PROVENANCE.json'}")
    for source in provenance["sources"]:
        print(f"  {source['role']}")
        for artefact in source["artefacts"]:
            extra = ""
            if "nombre_de_cas" in artefact:
                extra = f"  {artefact['nombre_de_cas']:>5} cas"
            if "nombre_de_fichiers" in artefact:
                extra += f" / {artefact['nombre_de_fichiers']} fichiers"
            print(
                f"    {artefact['fichier']:46} {artefact['octets']:>8} o  "
                f"{artefact['sha256'][:12]}{extra}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
