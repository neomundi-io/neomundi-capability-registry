"""Les controles du Technology Asset Catalog, et de son lien au registre.

🔴 Le lien est la raison d etre de ces controles. Un catalogue dont les liens ne
sont pas verifies pourrit en silence : une capacite renommee laisse un actif
pointant vers rien, et personne ne le sait.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from neomundi_capacites.catalogue import (
    CHAMPS_NON_TECHNIQUES,
    ETATS_DE_SERVICE,
    NATURES,
    VISIBILITES,
    CatalogueRefuse,
    capacites_sans_actif,
    charger,
)
from neomundi_capacites.registre import VERSION_EN_SERVICE, racine_en_service
from neomundi_capacites.registre import charger as charger_registre

RACINE = Path(__file__).resolve().parents[1]
# 🔴 La version EN SERVICE, declaree une seule fois dans le paquet.
CATALOGUE = RACINE / "catalogue" / "neomundi" / VERSION_EN_SERVICE
REGISTRE = racine_en_service()


@pytest.fixture(scope="module")
def registre():
    return charger_registre(REGISTRE)


@pytest.fixture(scope="module")
def connues(registre) -> frozenset[str]:
    """Toutes les capacites DECLAREES -- comptabilisees ou non."""
    return frozenset(
        c.identifiant for c in (*registre.comptabilisees, *registre.sans_temoin)
    )


@pytest.fixture(scope="module")
def catalogue(connues):
    return charger(CATALOGUE, connues)


@pytest.fixture(scope="module")
def brut() -> dict:
    return json.loads((CATALOGUE / "catalogue.json").read_text(encoding="utf-8"))


def _altere(tmp_path: Path, brut: dict, indice: int = 0, **patch: object) -> Path:
    copie = json.loads(json.dumps(brut))
    copie["actifs"][indice].update(patch)
    (tmp_path / "catalogue.json").write_text(
        json.dumps(copie, ensure_ascii=False), encoding="utf-8"
    )
    return tmp_path


# --------------------------------------------------------------------------
# Le catalogue reel, et ce qu il dit
# --------------------------------------------------------------------------


def test_le_catalogue_reel_se_charge_et_porte_dix_sept_actifs(catalogue) -> None:
    assert catalogue.version == VERSION_EN_SERVICE
    assert len(catalogue.actifs) == 17
    assert all(a.identifiant.startswith("ASSET-") for a in catalogue.actifs)


def test_tout_CAP_cite_EXISTE_dans_le_registre(catalogue, connues) -> None:
    """🔴 LE controle du lien. Sans lui, le catalogue pourrit en silence."""
    cites = {c for a in catalogue.actifs for c in a.capacites}
    assert cites, "aucune capacite citee : le lien ne serait pas etabli"
    assert cites <= connues
    assert len(cites) == 37, (
        "les 37 capacites COMPTABILISEES doivent toutes etre portees"
    )


def test_aucune_capacite_SANS_TEMOIN_n_est_portee_par_un_actif(
    catalogue, registre
) -> None:
    """🔴 Un actif qui porterait une absence la rendrait presentable.

    ⚠ Le defaut que ce controle ferme : ma premiere derivation excluait sur le
    COMPOSANT (`aucun`), et laissait passer
    `CAP-BUSINESS-COUT-D-INFERENCE-EVITE` -- composant reel
    (`business/cost_engine`), mais aucun temoin. Le critere est le TEMOIN.
    """
    portees = {c for a in catalogue.actifs for c in a.capacites}
    sans_temoin = {c.identifiant for c in registre.sans_temoin}
    assert len(sans_temoin) == 4
    assert not (portees & sans_temoin), (
        "une capacite declaree sans temoin est portee par un actif"
    )


def test_toute_capacite_COMPTABILISEE_est_portee_par_au_moins_un_actif(
    catalogue, registre
) -> None:
    """⚠ Une capacite que personne ne possede est soit un fantome, soit un
    actif manquant au catalogue. Dans les deux cas, il y a a dire."""
    comptabilisees = frozenset(c.identifiant for c in registre.comptabilisees)
    orphelines = capacites_sans_actif(catalogue, comptabilisees)
    assert orphelines == (), f"capacites comptabilisees sans actif : {orphelines}"


def test_les_trois_champs_NON_TECHNIQUES_sont_ABSENTS_sur_les_dix_sept(
    catalogue,
) -> None:
    """🔴 Proprietaire, droits et couts sont des faits juridiques.

    Les deviner serait pire qu un catalogue absent : on s en servirait pour
    decider d une cession ou d une licence.
    """
    absences = catalogue.decomptes()["absences_declarees"]
    assert set(absences) == set(CHAMPS_NON_TECHNIQUES)
    assert all(n == 17 for n in absences.values()), absences
    assert all(a.non_technique_renseigne == () for a in catalogue.actifs)


def test_le_catalogue_compte_ses_ABSENCES_et_pas_seulement_ses_entrees(
    catalogue,
) -> None:
    """Un catalogue qui ne compte pas ses absences se lit comme complet."""
    decomptes = catalogue.decomptes()
    assert "absences_declarees" in decomptes
    assert decomptes["capacites_portees"] == 37


def test_un_DEPOT_peut_porter_PLUSIEURS_actifs(catalogue) -> None:
    """⚠ L API de mesure, le portail et les evaluateurs vivent dans le meme
    depot. Les fondre en un actif effacerait trois lots de droits distincts."""
    backend = [
        a.identifiant
        for a in catalogue.actifs
        if a.depot == "neomundi-io/Backend_plateforme_v2"
    ]
    assert len(backend) == 3


def test_le_corpus_MED_porte_sa_LICENCE_RESTRICTIVE(catalogue) -> None:
    """🔴 Le jeu de donnees amont interdit la publication de son texte."""
    med = catalogue.actif("ASSET-CORPUS-MED")
    assert med.nature == "jeu_de_donnees"
    assert med.visibilite == "sans_depot"
    assert med.depot is None
    assert any("LICENCE RESTRICTIVE" in x for x in med.limites)
    assert any("interdit la publication" in x for x in med.limites)
    # ⚠ Et le defaut d integrite constate sur ce terrain est consigne ici.
    assert any("code 1" in x for x in med.limites)


def test_un_corpus_ne_porte_AUCUNE_capacite_et_le_DIT(catalogue) -> None:
    """Un corpus est un materiau, pas un savoir-faire."""
    for identifiant in ("ASSET-CORPUS-MED", "ASSET-CORPUS-EU-AI-ACT"):
        actif = catalogue.actif(identifiant)
        assert actif.capacites == ()
        assert actif.pourquoi_aucune_capacite


def test_le_registre_ne_se_recense_PAS_lui_meme(catalogue) -> None:
    """🔴 Une capacite `CAP-REGISTRE-…` serait circulaire : le temoin de
    l existence du registre serait le registre."""
    actif = catalogue.actif("ASSET-REGISTRE-CAPACITES")
    assert actif.capacites == ()
    assert "circulaire" in (actif.pourquoi_aucune_capacite or "")


# --------------------------------------------------------------------------
# Ce que le chargeur REFUSE
# --------------------------------------------------------------------------


def test_un_CAP_inconnu_du_registre_est_REFUSE(
    tmp_path: Path, brut: dict, connues
) -> None:
    altere = _altere(tmp_path, brut, capacites=["CAP-QUI-N-EXISTE-PAS"])
    with pytest.raises(CatalogueRefuse, match="INCONNUE du registre"):
        charger(altere, connues)


def test_un_identifiant_sans_prefixe_ASSET_est_REFUSE(
    tmp_path: Path, brut: dict, connues
) -> None:
    """🔴 Le prefixe rend un id d actif inconfondable avec un `CAP-`."""
    altere = _altere(tmp_path, brut, id="API-MESURE")
    with pytest.raises(CatalogueRefuse, match="ASSET-"):
        charger(altere, connues)


def test_un_actif_SANS_capacite_et_SANS_raison_est_REFUSE(
    tmp_path: Path, brut: dict, connues
) -> None:
    """⚠ Il se lirait comme un oubli."""
    altere = _altere(
        tmp_path, brut, capacites=[], pourquoi_aucune_capacite=None
    )
    with pytest.raises(CatalogueRefuse, match="se lit comme un oubli"):
        charger(altere, connues)


def test_un_actif_qui_cite_des_capacites_ET_dit_n_en_porter_aucune_est_REFUSE(
    tmp_path: Path, brut: dict, connues
) -> None:
    altere = _altere(
        tmp_path, brut, pourquoi_aucune_capacite="un corpus n en porte pas"
    )
    with pytest.raises(CatalogueRefuse, match="L une des deux"):
        charger(altere, connues)


def test_une_NATURE_hors_du_domaine_ferme_est_REFUSEE(
    tmp_path: Path, brut: dict, connues
) -> None:
    altere = _altere(tmp_path, brut, nature="application")
    with pytest.raises(CatalogueRefuse, match="hors du domaine ferme"):
        charger(altere, connues)
    assert "corpus" in NATURES
    assert "jeu_de_donnees" in NATURES


def test_une_VISIBILITE_et_un_ETAT_hors_domaine_sont_REFUSES(
    tmp_path: Path, brut: dict, connues
) -> None:
    for patch in ({"visibilite": "interne"}, {"etat": "deploye"}):
        altere = _altere(tmp_path, brut, **patch)
        with pytest.raises(CatalogueRefuse, match="hors du domaine ferme"):
            charger(altere, connues)
    assert VISIBILITES == ("prive", "public", "sans_depot")
    # ⚠ `deploye` n est PAS dans le domaine, a dessein : la seule autorite sur
    # ce qui tourne est l etiquette de l image.
    assert "deploye" not in ETATS_DE_SERVICE


def test_une_capacite_citee_DEUX_FOIS_est_REFUSEE(
    tmp_path: Path, brut: dict, connues
) -> None:
    premiere = brut["actifs"][0]["capacites"][0]
    altere = _altere(tmp_path, brut, capacites=[premiere, premiere])
    with pytest.raises(CatalogueRefuse, match="deux fois"):
        charger(altere, connues)


def test_un_actif_en_DOUBLE_est_REFUSE(
    tmp_path: Path, brut: dict, connues
) -> None:
    copie = json.loads(json.dumps(brut))
    copie["actifs"].append(dict(copie["actifs"][0]))
    (tmp_path / "catalogue.json").write_text(
        json.dumps(copie, ensure_ascii=False), encoding="utf-8"
    )
    with pytest.raises(CatalogueRefuse, match="en double"):
        charger(tmp_path, connues)


def test_un_COUT_non_numerique_est_REFUSE(
    tmp_path: Path, brut: dict, connues
) -> None:
    """🔴 `null` veut dire ABSENT DECLARE -- jamais zero : un cout nul est une
    affirmation, une absence n en est pas une."""
    altere = _altere(tmp_path, brut, cout_annuel_eur="inconnu")
    with pytest.raises(CatalogueRefuse, match="ABSENT DECLARE"):
        charger(altere, connues)


def test_un_registre_VIDE_rend_le_lien_INVERIFIABLE_et_est_REFUSE(
    brut: dict,
) -> None:
    """Un lien non verifiable est un lien non verifie."""
    with pytest.raises(CatalogueRefuse, match="ne pourrait pas etre verifie"):
        charger(CATALOGUE, frozenset())


# --------------------------------------------------------------------------
# Les deux artefacts ne se melangent pas
# --------------------------------------------------------------------------


def test_aucun_actif_ne_porte_un_champ_du_REGISTRE(brut: dict) -> None:
    """🔴 Deux artefacts, deux autorites. Un champ de l un chez l autre est le
    debut de la fusion des deux."""
    champs_du_registre = {
        "sait_faire",
        "temoins",
        "qualification",
        "donnees_exploitees",
        "preuves_produites",
        "automatisation",
    }
    for actif in brut["actifs"]:
        intrus = champs_du_registre & set(actif)
        assert not intrus, f"{actif['id']} porte {intrus}, champs du registre"


def test_le_catalogue_declare_que_la_dependance_va_dans_UN_sens(brut: dict) -> None:
    """🔴 Le catalogue DEPEND du registre, jamais l inverse."""
    sens = brut["le_lien_au_registre"]["sens"]
    assert "DEPEND du registre" in sens
    assert "jamais l inverse" in sens
    # Et la derivation est declaree, pas ecrite a la main.
    assert "DERIVES" in brut["le_lien_au_registre"]["derivation"]


def test_le_catalogue_cite_la_VERSION_du_registre_qui_l_a_produit(
    brut: dict, registre
) -> None:
    assert (
        brut["le_lien_au_registre"]["registre_version"]
        == registre.registre_version
    )
