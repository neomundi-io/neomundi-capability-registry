"""La lecture des attendus : epreuve positive et contre-epreuves discriminantes.

🔴 **Ce que ce script est, et ce qu il n est PAS.** Il lit une donnee de ce
depot et l imprime pour le verificateur distribue de l autorite. Il ne compare
rien et ne porte aucune politique de refus : celle-la vit dans **un seul**
endroit, et l ecrire ici la dupliquerait.

🔴 **Un perimetre vide n est pas un accord**, et c est la contre-epreuve qui
compte. Elle est ecrite ICI, au moment ou le garde est ecrit -- pas apres qu une
mutation l ait revelee. Le motif a deja coute trois fois dans ce chantier : une
branche de refus qui ne se produit jamais dans le cas normal est, pour les
tests, du CODE MORT.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
SCRIPT = RACINE / "scripts" / "attendus_contrats.py"
PROVENANCE = RACINE / "temoins" / "PROVENANCE.json"

SUJET_AMONT = "schemas/neomundi.evidence.dossier-1.schema.json"


def _module():
    specification = importlib.util.spec_from_file_location("attendus", SCRIPT)
    assert specification and specification.loader
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


def test_la_provenance_declare_bien_un_temoin_de_contrat() -> None:
    """Le prerequis de tout le reste : la donnee existe et a la forme attendue."""
    provenance = json.loads(PROVENANCE.read_text(encoding="utf-8"))
    trouves = [
        artefact
        for source in provenance["sources"]
        for artefact in source.get("artefacts", [])
        if artefact["fichier"].endswith("dossier-1.schema.json")
    ]
    assert trouves, "aucun temoin de contrat dossier-1 declare"
    for artefact in trouves:
        assert artefact["chemin_source"] == SUJET_AMONT
        assert len(artefact["sha256"]) == 64


def test_la_lecture_rend_le_couple_attendu() -> None:
    """EPREUVE POSITIVE. La forme est exactement celle que le verificateur attend."""
    module = _module()
    lignes = module.attendus("dossier-1.schema.json")
    assert lignes, "aucun attendu lu"
    for ligne in lignes:
        nom, _, empreinte = ligne.partition("=")
        assert nom == SUJET_AMONT
        assert len(empreinte) == 64
        assert all(c in "0123456789abcdef" for c in empreinte)


def test_un_perimetre_vide_est_REFUSE_jamais_un_accord() -> None:
    """🔴 CONTRE-EPREUVE. Zero attendu rend 3, et n imprime rien d exploitable.

    Sans ce refus, l appelant construirait un appel sans `--attendu` : le
    verificateur rendrait un usage incorrect, et le diagnostic pointerait
    l outil plutot que la donnee manquante.
    """
    module = _module()
    code = module.main(["--motif", "un-contrat-qui-n-existe-pas.json"])
    assert code == 3, "un perimetre vide doit REFUSER"


def test_une_provenance_illisible_rend_NON_TESTE(monkeypatch, capsys, tmp_path: Path) -> None:
    """CONTRE-EPREUVE. Un JSON casse n est pas un accord.

    🔴 Et le MESSAGE est asservi, pas seulement le code. Une mutation a montre
    que deux chemins rendaient `3` pour des raisons differentes : sans assertion
    sur le texte, desarmer l un ne se voyait pas. Un code de sortie juste pour
    la mauvaise raison envoie chercher la panne ailleurs.
    """
    module = _module()
    casse = tmp_path / "PROVENANCE.json"
    casse.write_text("{ pas du json", encoding="utf-8")
    monkeypatch.setattr(module, "PROVENANCE", casse)
    assert module.main([]) == 3
    assert "illisible" in capsys.readouterr().err


def test_une_provenance_absente_rend_NON_TESTE(monkeypatch, capsys, tmp_path: Path) -> None:
    """CONTRE-EPREUVE. L absence n est pas un accord.

    ⚠ L absence passe par le MEME chemin que l illisibilite --
    `FileNotFoundError` derive d `OSError` -- et c est voulu : un seul chemin,
    un seul message, rien a desarmer en double.
    """
    module = _module()
    monkeypatch.setattr(module, "PROVENANCE", tmp_path / "jamais-ecrite.json")
    assert module.main([]) == 3
    assert "illisible" in capsys.readouterr().err


@pytest.mark.parametrize("empreinte", ["court", "", "a" * 63, None, 42])
def test_un_temoin_a_empreinte_malformee_est_ECARTE(
    monkeypatch, tmp_path: Path, empreinte: object
) -> None:
    """🔴 CONTRE-EPREUVE. On n imprime jamais une ligne qu on sait illisible.

    ⚠ Le diagnostic doit pointer ICI -- notre provenance -- et pas l amont. Une
    ligne malformee transmise au verificateur le ferait refuser en nommant
    l autorite, ce qui enverrait chercher la panne au mauvais endroit.
    """
    module = _module()
    faux = {
        "sources": [
            {
                "role": "contrats_servis",
                "artefacts": [
                    {
                        "fichier": "contrats/dossier-1.schema.json",
                        "chemin_source": SUJET_AMONT,
                        "sha256": empreinte,
                    }
                ],
            }
        ]
    }
    chemin = tmp_path / "PROVENANCE.json"
    chemin.write_text(json.dumps(faux), encoding="utf-8")
    monkeypatch.setattr(module, "PROVENANCE", chemin)
    assert module.main([]) == 3, "une empreinte malformee ne doit pas etre imprimee"
