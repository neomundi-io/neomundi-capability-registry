"""La voie de production : declaree, fermee, exhaustive -- et la migration.

## 🔴 Pourquoi ce champ existe

La jointure P7 de `neomundi-evidence-coverage` avait besoin de savoir **ce qui
doit exister** pour que le temoin d une capacite soit producible chez un client.
Faute de cette donnee, elle avait employe un **proxy** : *« une exigence est
sensible a la topologie si au moins une de ses capacites est liee a une
topologie par la matrice »*.

**Mesure du defaut du proxy, sur le profil de reference :** **onze** exigences
contributives sur quinze etaient degradees alors qu **aucune** ne depend de la
voie `connecteur`. Le proxy sous-estimait la couverture, et il le faisait en
silence.

🔴 **La donnee n etait pas absente : elle etait NON STRUCTUREE.** Le champ
`composant` nomme le composant producteur des 41 capacites, en texte libre. Ce
lot la rend **declaree et fermee**.

## ⚠ Et pourquoi elle n est pas deduite

| deduire de | pourquoi c est faux |
|---|---|
| `domaine` | `CAP-PROTO-CHAINE-SANS-NOMMER-DE-DATASET` est de domaine `station` et vient du **protocol-runner** ; `CAP-SDK-MESURER-SANS-JAMAIS-LEVER` est de domaine `sdk` et sa voie est celle d un **connecteur**. Faux **deux** fois |
| `composant`, par recherche textuelle | 🔴 c est la lecon payee sur l instrumentation de CrewAI : trois conclusions tirees d un `grep` se sont revelees fausses avant que l execution ne tranche |

Elle est donc **declaree**, capacite par capacite, lue sur `sait_faire`,
`donnees_exploitees` et `preuves_produites`.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from neomundi_capacites.registre import (
    SCHEMA_EXIGEANT_LA_VOIE,
    VERSION_EN_SERVICE,
    VERSIONS_CHARGEABLES,
    VOIE_DES_ABSENCES,
    VOIES_DE_PRODUCTION,
    RegistreRefuse,
    charger,
    racine_en_service,
)

RACINE = Path(__file__).resolve().parents[1]
REGISTRES = RACINE / "registre" / "neomundi"


@pytest.fixture(scope="module")
def en_service():
    return charger(racine_en_service())


@pytest.fixture(scope="module")
def anterieur():
    return charger(REGISTRES / "2026-12-01")


# --------------------------------------------------------------------------
# La version en service, declaree une seule fois
# --------------------------------------------------------------------------


def test_la_version_en_service_est_declaree_UNE_fois_et_existe() -> None:
    """⚠ Avant, le chemin de version etait recopie dans huit etapes de CI et
    deux scripts. En oublier un aurait charge l ANCIENNE version en silence."""
    assert VERSION_EN_SERVICE in VERSIONS_CHARGEABLES
    assert racine_en_service().is_dir()
    assert (racine_en_service() / "capacites.json").is_file()
    # 🔴 Le chemin de version ne doit plus etre recopie dans les scripts.
    for script in sorted((RACINE / "scripts").glob("*.py")):
        source = script.read_text(encoding="utf-8")
        for version in VERSIONS_CHARGEABLES:
            assert f'"registre" / "neomundi" / "{version}"' not in source, script.name


def test_toutes_les_versions_declarees_chargeables_le_SONT() -> None:
    """🔴 Une preuve ne se modifie pas retroactivement : l ancienne version
    reste en place et reste lisible."""
    for version in VERSIONS_CHARGEABLES:
        registre = charger(REGISTRES / version)
        assert registre.registre_version == version
        assert registre.comptabilisees


def test_aucune_version_sur_le_disque_n_est_OUBLIEE() -> None:
    """⚠ Le controle qui garde le controle : une version ajoutee au disque et
    absente de `VERSIONS_CHARGEABLES` ne serait jamais chargee, et personne ne
    le saurait."""
    sur_le_disque = {d.name for d in REGISTRES.iterdir() if d.is_dir()}
    assert sur_le_disque == set(VERSIONS_CHARGEABLES), (
        sur_le_disque ^ set(VERSIONS_CHARGEABLES)
    )


# --------------------------------------------------------------------------
# La migration : ce qui change, et SURTOUT ce qui ne change pas
# --------------------------------------------------------------------------


def test_la_migration_n_ajoute_QUE_la_voie(en_service, anterieur) -> None:
    """🔴 LE controle de la migration. Aucune capacite ajoutee ni retiree, aucun
    temoin modifie, aucune qualification changee.

    ⚠ Sans ce cas, une revision de preuve pourrait voyager cachee dans une
    migration de schema -- et c est exactement ce qu une annotation additive ne
    doit jamais permettre.
    """
    avant = {c.identifiant: c for c in (*anterieur.comptabilisees, *anterieur.sans_temoin)}
    apres = {c.identifiant: c for c in (*en_service.comptabilisees, *en_service.sans_temoin)}
    assert set(avant) == set(apres)

    for identifiant, ancienne in avant.items():
        nouvelle = apres[identifiant]
        for champ in (
            "libelle",
            "domaine",
            "composant",
            "sait_faire",
            "donnees_exploitees",
            "resultats",
            "preuves_produites",
            "qualification",
            "automatisation",
            "dependances",
            "limites",
        ):
            assert getattr(ancienne, champ) == getattr(nouvelle, champ), (
                identifiant,
                champ,
            )
        assert len(ancienne.temoins) == len(nouvelle.temoins), identifiant
        assert ancienne.temoins == nouvelle.temoins, identifiant

    decomptes_avant = anterieur.decomptes()
    decomptes_apres = en_service.decomptes()
    for cle in ("declarees", "comptabilisees", "sans_temoin", "temoins_resolus",
                "par_domaine", "par_qualification", "par_automatisation"):
        assert decomptes_avant[cle] == decomptes_apres[cle], cle


def test_le_schema_anterieur_ne_declare_AUCUNE_voie(anterieur) -> None:
    """⚠ `None` n est PAS `aucune`. Le premier dit « ce registre ne le declare
    pas », le second « rien ne la produit ». Un consommateur qui les
    confondrait conclurait qu aucune capacite n est producible."""
    assert anterieur.schema_version < SCHEMA_EXIGEANT_LA_VOIE
    assert anterieur.voies_declarees is False
    for capacite in (*anterieur.comptabilisees, *anterieur.sans_temoin):
        assert capacite.voie_de_production is None, capacite.identifiant
    assert anterieur.decomptes()["par_voie_de_production"] == {}


# --------------------------------------------------------------------------
# Le domaine ferme, et son exhaustivite
# --------------------------------------------------------------------------


def test_CHAQUE_capacite_porte_une_voie_du_domaine_ferme(en_service) -> None:
    assert en_service.voies_declarees is True
    for capacite in (*en_service.comptabilisees, *en_service.sans_temoin):
        assert capacite.voie_de_production in VOIES_DE_PRODUCTION, capacite.identifiant


def test_AUCUNE_voie_du_domaine_ferme_n_est_VIDE(en_service) -> None:
    """⚠ Une valeur inatteignable est du vocabulaire decoratif. Les huit voies
    sont occupees -- si l une se vidait, c est qu elle a cesse de decrire quoi
    que ce soit, et il faudrait la retirer du domaine plutot que la garder."""
    vides = [v for v in VOIES_DE_PRODUCTION if not en_service.par_voie(v)]
    assert not vides, vides


def test_la_voie_des_absences_est_celle_des_absences_et_d_elles_SEULES(
    en_service,
) -> None:
    """🔴 Dans les DEUX sens. Une capacite temoignee qui porterait `aucune` se
    presenterait comme improductible alors qu elle est comptabilisee ; une
    absence qui porterait une vraie voie se presenterait comme productible."""
    for capacite in en_service.comptabilisees:
        assert capacite.voie_de_production != VOIE_DES_ABSENCES, capacite.identifiant
    for capacite in en_service.sans_temoin:
        assert capacite.voie_de_production == VOIE_DES_ABSENCES, capacite.identifiant
    assert len(en_service.par_voie(VOIE_DES_ABSENCES)) == len(en_service.sans_temoin)


def test_le_domaine_ferme_est_DOCUMENTE_dans_l_artefact(en_service) -> None:
    """⚠ Un domaine ferme sans definition oblige le consommateur a deviner ce
    que chaque valeur veut dire."""
    brut = json.loads(
        (racine_en_service() / "capacites.json").read_text(encoding="utf-8")
    )
    documentees = brut["domaines_fermes"]["voie_de_production"]
    assert set(documentees) == set(VOIES_DE_PRODUCTION)
    for voie, definition in documentees.items():
        assert len(definition) > 40, voie


def test_l_artefact_declare_ce_que_la_voie_N_ETABLIT_PAS() -> None:
    brut = json.loads(
        (racine_en_service() / "capacites.json").read_text(encoding="utf-8")
    )
    limites = " ".join(brut["ce_que_la_voie_de_production_N_ETABLIT_PAS"])
    assert "ne dit pas qu une preuve EXISTE" in limites
    assert "ne remplace pas le `composant`" in limites
    assert "revisable" in limites
    # 🔴 Et le motif du champ est ecrit, avec les deux cas ou le domaine aurait
    # donne une reponse fausse.
    pourquoi = brut["pourquoi_une_voie_de_production"]
    assert "CAP-PROTO-CHAINE-SANS-NOMMER-DE-DATASET" in pourquoi
    assert "CAP-SDK-MESURER-SANS-JAMAIS-LEVER" in pourquoi


# --------------------------------------------------------------------------
# Les voies qui comptent pour la jointure, verifiees sur PIECES
# --------------------------------------------------------------------------


def test_les_deux_cas_ou_le_DOMAINE_aurait_menti(en_service) -> None:
    """🔴 Les deux cas qui justifient un champ declare plutot qu une deduction."""
    proto = en_service.capacite("CAP-PROTO-CHAINE-SANS-NOMMER-DE-DATASET")
    assert proto.domaine == "station"
    assert "protocol-runner" in proto.composant
    assert proto.voie_de_production == "campagne"

    sdk = en_service.capacite("CAP-SDK-MESURER-SANS-JAMAIS-LEVER")
    assert sdk.domaine == "sdk"
    assert sdk.voie_de_production == "connecteur"


def test_une_deduction_depuis_le_COMPOSANT_serait_fausse(en_service) -> None:
    """🔴 Mesure, et c est l argument decisif contre une derivation.

    La chaine COMPLETE de `composant` repond sans ambiguite : aucun composant ne
    porte deux voies. ⚠ Mais personne ne derive sur la chaine complete -- on
    derive sur le PREMIER composant, ou par sous-chaine. Et la :

        `govern-v3` -> `moteur_de_mesure`, `exploitation_de_plateforme`, `aucune`

    **Trois reponses pour un prefixe.** Une derivation par sous-chaine aurait
    donc rendu une valeur fausse pour au moins deux capacites sur les vingt que
    `govern-v3` porte.
    """
    par_prefixe: dict[str, set[str | None]] = {}
    for capacite in (*en_service.comptabilisees, *en_service.sans_temoin):
        tete = capacite.composant.split(",")[0].strip()
        par_prefixe.setdefault(tete, set()).add(capacite.voie_de_production)

    ambigus = {t: sorted(v) for t, v in par_prefixe.items() if len(v) > 1}
    assert "govern-v3" in ambigus, ambigus
    assert len(ambigus["govern-v3"]) >= 3, ambigus["govern-v3"]

    # ⚠ Et deux capacites du MEME domaine `evaluateurs` ont des voies
    # differentes : le domaine ne repond pas davantage.
    sonde = en_service.capacite("CAP-EVAL-SONDE-DE-SANTE")
    juge = en_service.capacite("CAP-EVAL-JUGE-D-ANCRAGE")
    assert sonde.domaine == juge.domaine == "evaluateurs"
    assert sonde.voie_de_production == "exploitation_de_plateforme"
    assert juge.voie_de_production == "moteur_de_mesure"


def test_aucune_capacite_de_connecteur_n_est_citee_par_un_referentiel(
    en_service,
) -> None:
    """🔴 LE constat qui a fait refondre la jointure.

    Les deux capacites de voie `connecteur` sont les SEULES que la topologie
    d un hote gouverne directement -- et le registre ne les rattache a aucun
    referentiel, parce qu il n en rattache aucune. ⚠ Le fait mesurable ici est
    qu elles sont **deux sur 37** : une couverture reglementaire qui dependrait
    de la topologie dependrait de ces deux-la seulement.
    """
    connecteurs = en_service.par_voie("connecteur")
    assert len(connecteurs) == 2
    assert {c.identifiant for c in connecteurs} == {
        "CAP-SDK-MESURER-SANS-JAMAIS-LEVER",
        "CAP-INTEG-SPAN-SANS-AFFIRMER-LE-SERVI",
    }


# --------------------------------------------------------------------------
# Les cas negatifs
# --------------------------------------------------------------------------


def _registre_altere(tmp_path: Path, mutation) -> Path:
    import shutil

    altere = tmp_path / "registre"
    shutil.copytree(racine_en_service(), altere)
    cible = altere / "capacites.json"
    charge = json.loads(cible.read_text(encoding="utf-8"))
    mutation(charge)
    with cible.open("w", encoding="utf-8", newline="\n") as flux:
        flux.write(json.dumps(charge, ensure_ascii=False, indent=2) + "\n")
    return altere


def test_CAS_NEGATIF_une_voie_hors_du_domaine_ferme(tmp_path: Path) -> None:
    def voie_inventee(charge: dict) -> None:
        charge["capacites"][0]["voie_de_production"] = "par_magie"

    with pytest.raises(RegistreRefuse) as leve:
        charger(_registre_altere(tmp_path, voie_inventee))
    assert "hors du domaine ferme" in str(leve.value)


def test_CAS_NEGATIF_une_voie_ABSENTE_au_schema_qui_l_exige(tmp_path: Path) -> None:
    def voie_retiree(charge: dict) -> None:
        charge["capacites"][0].pop("voie_de_production")

    with pytest.raises(RegistreRefuse) as leve:
        charger(_registre_altere(tmp_path, voie_retiree))
    message = str(leve.value)
    assert "EXIGEE" in message
    assert "il devine" in message


def test_CAS_NEGATIF_une_capacite_TEMOIGNEE_qui_porte_la_voie_des_absences(
    tmp_path: Path,
) -> None:
    def absence_a_tort(charge: dict) -> None:
        for entree in charge["capacites"]:
            if entree.get("temoins"):
                entree["voie_de_production"] = VOIE_DES_ABSENCES
                return

    with pytest.raises(RegistreRefuse) as leve:
        charger(_registre_altere(tmp_path, absence_a_tort))
    assert "SANS TEMOIN, et d elles seules" in str(leve.value)


def test_CAS_NEGATIF_une_ABSENCE_qui_porte_une_vraie_voie(tmp_path: Path) -> None:
    def voie_a_tort(charge: dict) -> None:
        for entree in charge["capacites"]:
            if not entree.get("temoins"):
                entree["voie_de_production"] = "campagne"
                return

    with pytest.raises(RegistreRefuse) as leve:
        charger(_registre_altere(tmp_path, voie_a_tort))
    assert "se presenterait comme productible" in str(leve.value)


def test_CAS_NEGATIF_une_voie_servie_par_un_schema_qui_ne_la_declare_pas(
    tmp_path: Path,
) -> None:
    """⚠ Un champ servi par un schema anterieur ne serait lu par aucun
    consommateur conforme : il passerait pour declare sans l etre."""
    import shutil

    altere = tmp_path / "registre"
    shutil.copytree(REGISTRES / "2026-12-01", altere)
    cible = altere / "capacites.json"
    charge = json.loads(cible.read_text(encoding="utf-8"))
    charge["capacites"][0]["voie_de_production"] = "campagne"
    with cible.open("w", encoding="utf-8", newline="\n") as flux:
        flux.write(json.dumps(charge, ensure_ascii=False, indent=2) + "\n")

    with pytest.raises(RegistreRefuse) as leve:
        charger(altere)
    assert "ne sera lu par aucun consommateur conforme" in str(leve.value)


def test_CAS_NEGATIF_une_voie_inconnue_demandee_a_par_voie(en_service) -> None:
    with pytest.raises(RegistreRefuse) as leve:
        en_service.par_voie("par_magie")
    assert "hors du domaine ferme" in str(leve.value)
