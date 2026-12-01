"""Ce que le collecteur de temoins voit, et ce qu il ne voyait pas.

🔴 **Mesure le 2026-12-01.** Le motif Python du collecteur ne reconnaissait que
`def test_*`. Sur `neomundi-integrations`, l index portait **7** cas pour
`agent-framework` alors que le fichier en contient **21** -- les **14** autres
sont en `async def test_`.

⚠ **Le collecteur ne rendait pas une erreur : il rendait moins de temoins, en
silence.** C est le defaut le plus dangereux d un collecteur, parce qu un index
qui manque des cas **parait simplement plus modeste** -- et une capacite dont le
temoin de test a disparu sort du registre sans que rien ne rougisse.

Ces tests figent les deux faces de la correction : le motif accepte `async def`,
et il n accepte pas n importe quoi.
"""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path
from types import ModuleType

RACINE = Path(__file__).resolve().parents[1]


def _collecteur() -> ModuleType:
    """Charger le collecteur SANS l importer comme paquet.

    ⚠ `scripts/` n est pas dans le paquet distribue, a dessein : le collecteur
    importe `yaml` pour les manifestes, et le paquet n a aucune dependance
    d execution.
    """
    chemin = RACINE / "scripts" / "collecter_temoins.py"
    spec = importlib.util.spec_from_file_location("collecteur_temoins", chemin)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_le_motif_python_reconnait_async_def() -> None:
    """🔴 La correction du 2026-12-01, figee.

    ⚠ Les index DEJA collectes ne sont pas corriges par ce changement : une
    recollecte exige les dix depots en local, et en lancer une sans les avoir
    tous VIDERAIT les index des depots absents. L effet est a la prochaine
    collecte complete, et la matrice des topologies NOMME cette lacune.
    """
    motif = _collecteur().MOTIFS_DE_TEST[0][1]
    echantillon = (
        "async def test_streaming_is_refused_by_name(self) -> None:\n"
        "    def test_a_plain_case(self) -> None:\n"
        "    async def cas_un_dossier_valide(self) -> None:\n"
        "    async def controle_une_archive(self) -> None:\n"
    )
    trouves = re.findall(motif, echantillon, re.M)
    assert trouves == [
        "test_streaming_is_refused_by_name",
        "test_a_plain_case",
        "cas_un_dossier_valide",
        "controle_une_archive",
    ], trouves


def test_le_motif_python_n_accepte_PAS_n_importe_quoi() -> None:
    """⚠ Un motif trop large gonflerait l index de fonctions utilitaires, et un
    index gonfle est aussi faux qu un index creux."""
    motif = _collecteur().MOTIFS_DE_TEST[0][1]
    echantillon = (
        "def helper_test_quelque_chose(x):\n"
        "def testing_something(x):\n"
        "async def fixture_test_data(x):\n"
        "# def test_commente(x):\n"
        "await def test_pas_du_python(x):\n"
    )
    assert re.findall(motif, echantillon, re.M) == []


def test_les_quatre_familles_de_convention_sont_toujours_couvertes() -> None:
    """Le collecteur suit plusieurs conventions parce que les depots voisins en
    emploient plusieurs. 🔴 Un composant ecrit dans une convention de plus
    serait INVISIBLE, et sa capacite sortirait sans temoin de test."""
    motifs = _collecteur().MOTIFS_DE_TEST
    assert len(motifs) == 3
    fichiers = [m[0] for m in motifs]
    assert any(".py$" in f for f in fichiers)
    assert any("ts|tsx" in f or "test|spec" in f for f in fichiers)
    assert any(".rs$" in f for f in fichiers)
    # ⚠ Et `node_modules` reste EXCLU : le depot du Control Tower en suit
    # 19 881 fichiers, et les indexer noierait ses six vrais cas de test.
    assert any("node_modules" in f for f in fichiers)
