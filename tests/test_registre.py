"""La porte du registre canonique, MESUREE -- et elle a servi quatre fois.

🔴 En ecrivant ce registre, quatre temoins de type `test` citaient des noms ou
des chemins **transcrits de memoire**. Le chargeur les a refuses en les
nommant :

| faute | ce qui s est passe |
|---|---|
| `test_le_dossier_valide_contre_son_schema` | nom inexistant -- le vrai est `test_le_dossier_assemble_VALIDE_contre_son_schema` |
| deux tests cites dans le MAUVAIS fichier | le nom existait, le chemin non |
| `test_the_export_schema_is_explicit_not_a_dump` | nom entierement invente |
| `test_each_egress_channel_is_named_in_a_gate_call` | nom bon, chemin faux : `tests/` au lieu de `tests/test_core/` |

Une porte declarative les aurait tous laisses passer, et le registre aurait
compte des capacites appuyees sur des temoins qui n existent pas.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from neomundi_capacites.registre import (
    AUTOMATISATIONS,
    DOMAINES,
    MARQUEURS_REGLEMENTAIRES,
    QUALIFICATIONS,
    RACINE_TEMOINS,
    TYPES_DE_TEMOIN,
    RegistreRefuse,
    charger,
    racine_en_service,
)

RACINE = Path(__file__).resolve().parents[1]
# 🔴 La version EN SERVICE, pas une date recopiee : sans cela, une
# migration laisserait la version servie NON TESTEE, et la suite resterait
# verte sur un artefact que plus personne ne charge.
REGISTRE = racine_en_service()


@pytest.fixture(scope="module")
def registre():
    return charger(REGISTRE)


# --------------------------------------------------------------------------
# Le constat
# --------------------------------------------------------------------------


def test_le_registre_charge_et_separe_ce_qui_compte(registre) -> None:
    decomptes = registre.decomptes()
    assert decomptes["declarees"] == registre.total_declare
    assert decomptes["comptabilisees"] == len(registre.comptabilisees)
    assert decomptes["sans_temoin"] == len(registre.sans_temoin)
    assert decomptes["comptabilisees"] + decomptes["sans_temoin"] == decomptes[
        "declarees"
    ]


def test_les_treize_domaines_sont_un_domaine_ferme() -> None:
    assert len(DOMAINES) == 13
    assert set(DOMAINES) == {
        "api", "moteur_de_mesure", "evaluateurs", "station", "sdk", "mcp",
        "integrations", "evidence_engine", "verificateur", "control_tower",
        "tracabilite", "conservation", "provenance",
    }


def test_chaque_domaine_porte_au_moins_une_capacite(registre) -> None:
    """🔴 Un domaine vide serait une LACUNE, et elle doit se voir.

    Si ce cas echoue, ce n est pas une erreur : c est qu un domaine a ete
    ajoute au vocabulaire sans qu aucune capacite ne l occupe encore. Le
    message doit alors nommer le domaine, pas disparaitre.
    """
    vides = [d for d in DOMAINES if not registre.par_domaine(d)]
    assert not vides, (
        f"domaines sans aucune capacite comptabilisee : {vides}. Soit la "
        "cartographie est incomplete, soit le vocabulaire prevoit un domaine "
        "qui n existe pas."
    )


def test_les_quatre_absences_sont_inscrites_et_NON_comptabilisees(registre) -> None:
    """🔴 Elles sont ecrites POUR se voir.

    Une capacite inexistante qu on n ecrit pas disparait du raisonnement, et
    l absence cesse de se voir.
    """
    manquantes = {c.identifiant for c in registre.sans_temoin}
    assert manquantes == {
        "CAP-API-ENUMERER-UNE-PERIODE",
        "CAP-ANALYSER-LES-DONNEES-DE-SURVEILLANCE",
        "CAP-CONSERVATION-ETABLIE",
        "CAP-BUSINESS-COUT-D-INFERENCE-EVITE",
    }
    for capacite in registre.sans_temoin:
        assert capacite.comptabilisee is False
        assert capacite.qualification == "non_qualifie"
        assert capacite.limites, f"{capacite.identifiant} sans limite nommee"


def test_le_cout_d_INFERENCE_ne_se_confond_pas_avec_l_effort_DOCUMENTAIRE(
    registre,
) -> None:
    """🔴 Deux objets qui portent le mot « cout » et ne se somment JAMAIS.

    `govern-v3/app/business/cost_engine.py` transforme un Delta-E en cout
    d INFERENCE evite, et se declare lui-meme « currently unused in OBS-only
    mode ». L effort documentaire HUMAIN evite est un objet entierement
    different -- c est le lot `C05` du chantier Evidence Coverage.

    Le registre doit porter cet avertissement, parce que la confusion est
    probable et qu elle gonflerait une economie annoncee.
    """
    capacite = registre.capacite("CAP-BUSINESS-COUT-D-INFERENCE-EVITE")
    joint = " ".join(capacite.limites)
    assert "DOCUMENTAIRE" in joint
    assert "C05" in joint
    assert "unused in OBS-only mode" in joint


def test_tous_les_temoins_resolvent(registre) -> None:
    """Le chargement aurait leve si un seul ne resolvait pas."""
    total = sum(len(c.temoins) for c in registre.comptabilisees)
    assert total == registre.decomptes()["temoins_resolus"]
    assert total >= 2 * len(registre.comptabilisees) - 20
    assert all(t.reference for c in registre.comptabilisees for t in c.temoins)


# --------------------------------------------------------------------------
# 🔴 Transversalite : aucun rattachement reglementaire
# --------------------------------------------------------------------------


def test_aucune_capacite_ne_cite_une_exigence_reglementaire(registre) -> None:
    """🔴 LA propriete qui fait de ce registre un actif transversal.

    Un registre qui porterait des identifiants d exigence aurait tranche la
    couverture avant de l avoir instruite -- et il serait inutilisable pour un
    produit qui ne parle pas de ce referentiel-la.
    """
    for capacite in (*registre.comptabilisees, *registre.sans_temoin):
        texte = json.dumps(capacite.brut, ensure_ascii=False)
        for marqueur in MARQUEURS_REGLEMENTAIRES:
            assert marqueur not in texte, f"{capacite.identifiant} cite {marqueur}"


def test_le_registre_declare_ce_qu_il_N_EST_PAS() -> None:
    """🔴 Y compris la distinction avec l autre catalogue, qui existe.

    `neomundi-io/catalog-measurement-functions` est une carte d HYPOTHESES :
    ce que la primitive de mesure POURRAIT engendrer. Celui-ci est evidentiel.
    Les deux sont utiles et ne doivent pas fusionner -- l un regarde devant,
    l autre derriere.
    """
    brut = json.loads((REGISTRE / "capacites.json").read_text(encoding="utf-8"))
    reserves = " ".join(brut["ce_que_ce_registre_N_EST_PAS"])
    assert "catalog-measurement-functions" in reserves
    assert "HYPOTHESES" in reserves
    assert "matrice de couverture" in reserves
    assert "rapport d execution" in reserves


def test_le_paquet_n_a_AUCUNE_dependance_d_execution() -> None:
    """🔴 C est ce qui fait du registre un actif et non une annexe.

    La premiere version vivait dans le paquet du moteur de couverture : un
    futur produit ISO aurait du installer le moteur EU AI Act pour savoir ce
    que NeoMundi sait faire. La dependance allait a l envers.
    """
    pyproject = (RACINE / "pyproject.toml").read_text(encoding="utf-8")
    assert "dependencies = []" in pyproject
    # Et le module lui-meme n importe que la bibliotheque standard.
    source = (
        RACINE / "src" / "neomundi_capacites" / "registre.py"
    ).read_text(encoding="utf-8")
    for interdit in ("import yaml", "import pydantic", "import requests",
                     "neomundi_coverage", "neomundi_dossiers"):
        assert interdit not in source, f"le registre importe {interdit!r}"


# --------------------------------------------------------------------------
# Les sept champs demandes, et ce qu un temoin n etablit pas
# --------------------------------------------------------------------------


def test_chaque_capacite_porte_les_sept_champs(registre) -> None:
    """Sans eux, c est une ligne de catalogue et pas une capacite documentee."""
    for capacite in (*registre.comptabilisees, *registre.sans_temoin):
        assert capacite.sait_faire.strip(), capacite.identifiant
        assert capacite.donnees_exploitees.strip(), capacite.identifiant
        assert capacite.resultats.strip(), capacite.identifiant
        assert capacite.preuves_produites.strip(), capacite.identifiant
        assert capacite.qualification in QUALIFICATIONS, capacite.identifiant
        assert capacite.automatisation in AUTOMATISATIONS, capacite.identifiant
        assert "limites" in capacite.brut, capacite.identifiant


def test_chaque_temoin_porte_etablit_ET_n_etablit_pas(registre) -> None:
    """🔴 Un temoin qui ne dit pas ce qu il n etablit pas sera surlu."""
    for capacite in registre.comptabilisees:
        for temoin in capacite.temoins:
            assert temoin.etablit.strip(), f"{capacite.identifiant}/{temoin.reference}"
            assert temoin.n_etablit_pas.strip(), (
                f"{capacite.identifiant}/{temoin.reference}"
            )


def test_aucun_temoin_ne_revendique_un_PASSAGE(registre) -> None:
    """« La propriete est testee » et « le test est vert » sont deux phrases."""
    for capacite in registre.comptabilisees:
        for temoin in capacite.temoins:
            affirme = temoin.etablit.lower()
            for mot in ("est vert", "reussi", "sans echec"):
                assert mot not in affirme, (
                    f"{temoin.reference} revendique un passage : {mot!r}"
                )


def test_aucune_sorte_de_temoin_DOCUMENT(registre) -> None:
    """🔴 `EVPACK-028` : un module qui affirmait son independance sans l avoir."""
    assert "document" not in TYPES_DE_TEMOIN
    for capacite in registre.comptabilisees:
        for temoin in capacite.temoins:
            assert temoin.type in TYPES_DE_TEMOIN


# --------------------------------------------------------------------------
# Les refus
# --------------------------------------------------------------------------


def _registre_modifie(tmp_path: Path, mutation) -> Path:
    racine = tmp_path / "registre"
    racine.mkdir()
    brut = json.loads((REGISTRE / "capacites.json").read_text(encoding="utf-8"))
    mutation(brut)
    (racine / "capacites.json").write_text(
        json.dumps(brut, ensure_ascii=False), encoding="utf-8"
    )
    return racine


def test_un_NOM_DE_TEST_invente_est_refuse(tmp_path: Path) -> None:
    """🔴 Le cas qui s est produit pour de vrai, quatre fois."""

    def mutation(brut: dict) -> None:
        for capacite in brut["capacites"]:
            for temoin in capacite.get("temoins") or []:
                if temoin["type"] == "test":
                    temoin["nom"] = "test_une_propriete_que_personne_ne_surveille"
                    return

    with pytest.raises(RegistreRefuse, match="absent de l index"):
        charger(_registre_modifie(tmp_path, mutation))


def test_un_CHEMIN_de_test_faux_est_refuse(tmp_path: Path) -> None:
    """Le nom existe, le chemin non -- la quatrieme faute, exactement."""

    def mutation(brut: dict) -> None:
        for capacite in brut["capacites"]:
            for temoin in capacite.get("temoins") or []:
                if temoin["type"] == "test":
                    temoin["fichier"] = "tests/un/chemin/qui/n/existe/pas.py"
                    return

    with pytest.raises(RegistreRefuse, match="absent de l index"):
        charger(_registre_modifie(tmp_path, mutation))


def test_un_pointeur_de_contrat_qui_ne_resout_pas_est_refuse(tmp_path: Path) -> None:
    def mutation(brut: dict) -> None:
        for capacite in brut["capacites"]:
            for temoin in capacite.get("temoins") or []:
                if temoin["type"] == "contrat_servi":
                    temoin["pointeur"] = "/$defs/ChampQuiNExistePas/properties/x"
                    return

    with pytest.raises(RegistreRefuse, match="ne resout pas"):
        charger(_registre_modifie(tmp_path, mutation))


def test_un_cas_de_conformite_inconnu_est_refuse(tmp_path: Path) -> None:
    def mutation(brut: dict) -> None:
        for capacite in brut["capacites"]:
            for temoin in capacite.get("temoins") or []:
                if temoin["type"] == "cas_de_conformite":
                    temoin["id"] = "Z-99-un-cas-qui-n-existe-pas"
                    return

    with pytest.raises(RegistreRefuse, match="absent de l index"):
        charger(_registre_modifie(tmp_path, mutation))


def test_un_temoin_sur_un_composant_NON_COLLECTE_est_refuse(tmp_path: Path) -> None:
    """🔴 Un composant dont aucun index n existe ne peut rien temoigner."""

    def mutation(brut: dict) -> None:
        for capacite in brut["capacites"]:
            for temoin in capacite.get("temoins") or []:
                if temoin["type"] == "test":
                    temoin["composant"] = "un_composant_jamais_collecte"
                    return

    with pytest.raises(RegistreRefuse, match="aucun index de tests collecte"):
        charger(_registre_modifie(tmp_path, mutation))


def test_un_temoin_de_sorte_DOCUMENT_est_refuse(tmp_path: Path) -> None:
    """🔴 La tentation la plus probable : « c est ecrit dans le rapport »."""

    def mutation(brut: dict) -> None:
        brut["capacites"][0]["temoins"] = [
            {
                "type": "document",
                "reference": "un rapport qui l affirme",
                "etablit": "tout",
                "n_etablit_pas": "rien",
            }
        ]

    with pytest.raises(RegistreRefuse, match="hors du domaine ferme"):
        charger(_registre_modifie(tmp_path, mutation))


def test_une_qualification_sans_temoin_est_refusee(tmp_path: Path) -> None:
    """La conduite juste, quand rien ne temoigne, est `non_qualifie`."""

    def mutation(brut: dict) -> None:
        brut["capacites"][0]["temoins"] = []

    with pytest.raises(RegistreRefuse, match="sans aucun temoin"):
        charger(_registre_modifie(tmp_path, mutation))


def test_un_NON_QUALIFIE_qui_porte_un_temoin_est_refuse(tmp_path: Path) -> None:
    def mutation(brut: dict) -> None:
        for capacite in brut["capacites"]:
            if capacite["qualification"] == "non_qualifie":
                capacite["temoins"] = [
                    {
                        "type": "cas_de_conformite",
                        "composant": "evidence_public",
                        "id": "A-05-archive-valid",
                        "etablit": "quelque chose",
                        "n_etablit_pas": "autre chose",
                    }
                ]
                return

    with pytest.raises(RegistreRefuse, match="se contredisent"):
        charger(_registre_modifie(tmp_path, mutation))


def test_un_marqueur_REGLEMENTAIRE_est_refuse(tmp_path: Path) -> None:
    """🔴 La porte qui garde la transversalite."""

    def mutation(brut: dict) -> None:
        brut["capacites"][0]["limites"].append("couvre AIA-ART72-2")

    with pytest.raises(RegistreRefuse, match="TRANSVERSAL"):
        charger(_registre_modifie(tmp_path, mutation))


def test_un_domaine_hors_vocabulaire_est_refuse(tmp_path: Path) -> None:
    def mutation(brut: dict) -> None:
        brut["capacites"][0]["domaine"] = "un_domaine_invente"

    with pytest.raises(RegistreRefuse, match="hors du domaine ferme"):
        charger(_registre_modifie(tmp_path, mutation))


def test_un_champ_obligatoire_vide_est_refuse(tmp_path: Path) -> None:
    def mutation(brut: dict) -> None:
        brut["capacites"][0]["sait_faire"] = "   "

    with pytest.raises(RegistreRefuse, match="sait_faire"):
        charger(_registre_modifie(tmp_path, mutation))


def test_le_champ_LIMITES_absent_est_refuse(tmp_path: Path) -> None:
    """Une capacite sans borne nommee est la facon la plus courante de surlire."""

    def mutation(brut: dict) -> None:
        del brut["capacites"][0]["limites"]

    with pytest.raises(RegistreRefuse, match="limites"):
        charger(_registre_modifie(tmp_path, mutation))


def test_un_identifiant_en_double_est_refuse(tmp_path: Path) -> None:
    def mutation(brut: dict) -> None:
        brut["capacites"].append(dict(brut["capacites"][0]))

    with pytest.raises(RegistreRefuse, match="en double"):
        charger(_registre_modifie(tmp_path, mutation))


# --------------------------------------------------------------------------
# Les temoins eux-memes
# --------------------------------------------------------------------------


def test_un_temoin_ALTERE_est_refuse_avant_toute_resolution(tmp_path: Path) -> None:
    """🔴 Resoudre d abord serait croire des octets non encore etablis."""
    copie = tmp_path / "temoins"
    shutil.copytree(RACINE_TEMOINS, copie)
    cible = copie / "contrats" / "rgc-0.1.0.servi.json"
    cible.write_bytes(cible.read_bytes() + b" ")

    with pytest.raises(RegistreRefuse, match="empreinte declaree"):
        charger(REGISTRE, copie)


def test_un_temoin_ABSENT_est_refuse_en_le_nommant(tmp_path: Path) -> None:
    copie = tmp_path / "temoins"
    shutil.copytree(RACINE_TEMOINS, copie)
    (copie / "index" / "conformite-evidence_public.json").unlink()

    with pytest.raises(RegistreRefuse, match="temoin absent"):
        charger(REGISTRE, copie)


def test_la_provenance_nomme_chaque_commit(registre) -> None:
    """Un temoin orphelin n est pas tracable."""
    vus = 0
    for source in registre.provenance["sources"]:
        for commit in (source.get("commits") or {}).values():
            assert len(str(commit)) == 40, source["role"]
            vus += 1
        if "commit" in source:
            assert len(str(source["commit"])) == 40, source["role"]
            vus += 1
    assert vus >= 10, f"seulement {vus} commit(s) declare(s)"


def test_le_contrat_govern_rest_porte_l_empreinte_relevee_en_PRODUCTION(
    registre,
) -> None:
    """🟢 Le temoin le plus fort du registre, et il vaut d etre nomme.

    Le sha256 de la copie du contrat `govern-rest-1.0` **commence par les
    octets de l `ETag`** releve sur la production le 2026-11-28.
    """
    artefacts = [
        a
        for s in registre.provenance["sources"]
        for a in s["artefacts"]
        if a["fichier"].endswith("govern-rest-1.0.servi.json")
    ]
    assert len(artefacts) == 1
    assert artefacts[0]["sha256"].startswith("8e27a9110298a9b9")


def test_les_quatre_conventions_de_test_sont_toutes_employees(registre) -> None:
    """🔴 Deux ont ete trouvees en se cognant dedans, et il faut qu elles restent.

    L outil ne rendait pas une erreur quand il en manquait une : il rendait
    MOINS de temoins, en silence. Un registre qui manque de temoins parait
    simplement plus modeste.
    """
    composants = {t.composant for c in registre.comptabilisees for t in c.temoins}
    # Au moins un temoin de test sur un composant Python (`def test_`), un
    # composant a `def cas_`/`def controle_`, un composant JS, et un Rust.
    for attendu in ("api", "dossiers", "gateway", "mcp"):
        assert attendu in composants, (
            f"aucun temoin sur {attendu!r} : une convention de test a cesse "
            "d etre couverte, et le registre a perdu des temoins en silence"
        )
