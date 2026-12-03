"""Ce que la matrice des topologies tient, et ce qu elle refuse.

🔴 **Les assertions portent sur des PROPRIETES, pas sur des totaux figes.** Le
nombre de topologies augmentera -- figer 34 ferait rougir la suite a chaque
topologie ajoutee, c est-a-dire a chaque progres. Les seuls nombres figes sont
ceux dont le CHANGEMENT est l information : le nombre d integrations collectees,
et le fait qu aucune topologie ne declare une verification autonome.

⚠ Et chaque contre-exemple exige que le refus NOMME la chose qui manque. Un
chargeur qui refuse sans dire quoi oblige a relire le chargeur.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from neomundi_capacites.registre import MARQUEURS_REGLEMENTAIRES, racine_en_service
from neomundi_capacites.registre import charger as charger_registre
from neomundi_capacites.topologies import (
    CHAMPS_DU_REGISTRE,
    DISPONIBILITES,
    ETATS,
    ETATS_DE_PREUVE,
    FACETTES_DE_PREUVE,
    NIVEAUX_DE_PREUVE,
    ORIGINES,
    PROVENANCES,
    ROLES_DE_RATTACHEMENT,
    MatriceRefusee,
    charger,
)
from neomundi_capacites.topologies import (
    racine_en_service as racine_matrice_en_service,
)

RACINE = Path(__file__).resolve().parents[1]
MATRICE = racine_matrice_en_service()
SOURCES = RACINE / "sources"
TEMOINS = RACINE / "temoins"
EXEMPLES = Path(__file__).resolve().parent / "exemples"
SOURCES_D_EXEMPLE = EXEMPLES / "sources"
CONTRAT = RACINE / "contrats" / "neomundi.topologies-1.schema.json"


@pytest.fixture(scope="module")
def capacites_declarees() -> frozenset[str]:
    registre = charger_registre(racine_en_service())
    return frozenset(
        c.identifiant for c in (*registre.comptabilisees, *registre.sans_temoin)
    )


@pytest.fixture(scope="module")
def matrice(capacites_declarees: frozenset[str]):
    return charger(MATRICE, capacites_declarees, SOURCES, TEMOINS)


# --------------------------------------------------------------------------
# La matrice en service
# --------------------------------------------------------------------------


def test_la_matrice_en_service_charge_et_resout_toutes_ses_phases(matrice) -> None:
    decomptes = matrice.decomptes()
    assert decomptes["topologies"] >= 30
    assert decomptes["phases_resolues"] >= 40
    # 🔴 Chaque phase resolue l a ete contre les OCTETS d un releve verifie par
    # empreinte. Si `_Sources` n avait rien charge, il n y aurait rien a
    # resoudre et le chargement passerait en ne mesurant RIEN.
    assert len(matrice.provenance["preuves"]) >= 15


def test_les_dix_integrations_de_la_bibliotheque_sont_toutes_couvertes(matrice) -> None:
    """🔴 Le nombre EST l information ici : une integration ajoutee au depot
    source et absente de la matrice doit faire rougir, pas passer."""
    assert len(matrice.integrations) == 10
    for integration in matrice.integrations:
        assert matrice.par_integration(integration.slug), integration.slug


def test_toute_topologie_e2_demontree_cite_une_phase_SOUMISE(matrice) -> None:
    """🔴 LA PORTE, exercee sur la matrice en service."""
    for topologie in matrice.topologies:
        if topologie.etat == "demontre" and topologie.niveau_de_preuve == "e2":
            assert topologie.demontree_en_reel, topologie.identifiant
            assert any(p.soumise for p in topologie.phases), topologie.identifiant


def test_aucune_topologie_non_testee_ne_cite_un_releve(matrice) -> None:
    for topologie in matrice.topologies:
        if topologie.etat in ("non_teste", "theorique"):
            assert not topologie.phases, topologie.identifiant
            assert topologie.niveau_de_preuve == "e0", topologie.identifiant


def test_un_refus_est_un_fait_et_non_une_absence(matrice) -> None:
    """⚠ Un `non_supporte` au niveau `e2` porte une phase NON soumise, avec son
    statut. « Refuse sur un appel reel » et « jamais essaye » sont distincts."""
    refuses_en_reel = [
        t
        for t in matrice.topologies
        if t.etat == "non_supporte" and t.niveau_de_preuve == "e2"
    ]
    assert refuses_en_reel, "aucun refus eprouve : la distinction n est pas exercee"
    for topologie in refuses_en_reel:
        assert topologie.refus_demontre, topologie.identifiant
        assert not any(p.soumise for p in topologie.phases), topologie.identifiant
        assert all(p.statut for p in topologie.phases), topologie.identifiant


def test_une_verification_autonome_DEMONTREE_est_adossee_a_son_releve(matrice) -> None:
    """🔴 MIS A JOUR le 2026-12-03, avec la preuve -- et non supprime.

    La version precedente de ce test exigeait qu AUCUNE topologie ne declare
    une verification autonome, parce que `EVPACK-040` gelait l emission du
    contrat RGC. Sa docstring prescrivait : « le jour ou l emission reprend et
    qu une topologie l etablit, CE test doit etre MIS A JOUR avec la preuve --
    pas supprime. » C est ce jour.

    🔴 CE QUI A ETE MESURE. Le gel portait sur l EMISSION : les observations
    emises AVANT le gel portent toujours leur contrat. Quatre `request_id` de
    `TOPO-OTEL-INTERACTION-DECLAREE`, du 2026-11-26, rendent HTTP 200 sur la
    route PUBLIQUE `GET /v1/rgc/verify/{id}` avec `valid`, `signature_valid` et
    `payload_hash_match` vrais -- la ou les observations du 2026-12-01 rendent
    404. La difference n est pas l integration : c est la DATE.

    ⚠ Ce test n affirme plus un etat du monde -- « aucune » -- mais une
    RELATION : toute topologie qui declare `demontre` doit etre adossee a un
    relevé dont les criteres sont nommes. Un etat du monde perime ; une
    relation tient.
    """
    demontrees = [
        t for t in matrice.topologies
        if t.preuves["verification_autonome"] == "demontre"
    ]
    # 🔴 Au moins une, sinon le garde du chargeur est ARME et jamais EXERCE --
    # et un controle qui n eprouve rien ressemble a un controle qui tient.
    assert demontrees, (
        "aucune topologie ne declare une verification autonome : le garde du "
        "chargeur n est plus exerce par le corpus en service"
    )
    for topologie in demontrees:
        references = topologie.brut["references"]
        releve = references.get("verification_rgc")
        assert releve, f"{topologie.identifiant} : `demontre` sans relevé"
        assert releve.get("criteres"), (
            f"{topologie.identifiant} : relevé cite sans critere nomme -- "
            "s adosser au titre d un relevé n est pas s adosser a son contenu"
        )
        # 🔴 L INVARIANT QUE RIEN NE GARDAIT. Une verification autonome
        # DEMONTREE alors que l integrite ou l authenticite resteraient
        # `non_teste` serait incoherente : c est la MEME epreuve qui etablit que
        # les octets sont ceux qui ont ete empreints et que leur origine tient
        # contre une cle externe. Les declarer separement laisserait croire
        # qu une verification par un tiers peut exister sans integrite.
        for facette in ("integrite", "authenticite"):
            assert topologie.preuves[facette] == "demontre", (
                f"{topologie.identifiant} : `verification_autonome` vaut "
                f"`demontre` et `{facette}` vaut "
                f"{topologie.preuves[facette]!r} -- la meme epreuve etablit les "
                "trois, et les dissocier serait annoncer une verification sans "
                "integrite"
            )
        # ⚠ Et la reserve doit etre ECRITE : une facette `demontre` qu on cite
        # sans ses limites se lit comme une garantie de conformite.
        # ⚠ Dans le BRUT : `topologie.preuves` est filtre sur les facettes
        # declarees, et `note` n en est pas une. Le chercher la rendait ce
        # controle faussement rouge sur une note pourtant presente.
        note = (topologie.brut.get("preuves") or {}).get("note") or ""
        assert "N ETABLIT PAS" in note.upper(), (
            f"{topologie.identifiant} : facette `demontre` sans reserve ecrite"
        )


def test_une_persistance_demontree_est_toujours_adossee_a_une_relecture(matrice) -> None:
    for topologie in matrice.topologies:
        if topologie.preuves["persistance"] == "demontre":
            assert topologie.preuves["relecture"] == "demontre", topologie.identifiant


def test_chaque_topologie_cite_au_moins_une_capacite_du_registre(
    matrice, capacites_declarees: frozenset[str]
) -> None:
    for topologie in matrice.topologies:
        assert topologie.capacites, topologie.identifiant
        assert set(topologie.capacites) <= capacites_declarees, topologie.identifiant


def test_le_role_du_rattachement_s_accorde_toujours_a_l_etat(matrice) -> None:
    for topologie in matrice.topologies:
        assert topologie.etat in ROLES_DE_RATTACHEMENT[topologie.role], (
            topologie.identifiant
        )


def test_la_matrice_ne_porte_AUCUN_marqueur_reglementaire() -> None:
    brut = (MATRICE / "topologies.json").read_text(encoding="utf-8")
    for marqueur in MARQUEURS_REGLEMENTAIRES:
        assert marqueur not in brut, marqueur


def test_la_matrice_et_le_registre_ne_se_melangent_pas() -> None:
    """🔴 Deux autorites distinctes. Un champ de l un chez l autre est le debut
    de la fusion des deux -- et la fusion ferait de la matrice un registre
    parallele."""
    brut = json.loads((MATRICE / "topologies.json").read_text(encoding="utf-8"))
    intrus = [
        (t["id"], sorted(set(CHAMPS_DU_REGISTRE) & set(t)))
        for t in brut["topologies"]
        if set(CHAMPS_DU_REGISTRE) & set(t)
    ]
    assert not intrus, intrus
    source = (
        RACINE / "src" / "neomundi_capacites" / "topologies.py"
    ).read_text(encoding="utf-8")
    for interdit in ("import yaml", "neomundi_coverage", "neomundi_dossiers"):
        assert interdit not in source, interdit


def test_chaque_topologie_nomme_ses_limites_et_ses_extensions(matrice) -> None:
    """⚠ Le controle porte sur la PRESENCE du champ, pas sur son remplissage :
    une topologie refusee par conception peut n avoir qu une extension, et une
    extension peut etre « non qualifiable a notre main »."""
    for topologie in matrice.topologies:
        assert "limites" in topologie.brut, topologie.identifiant
        assert "extensions" in topologie.brut, topologie.identifiant
        for extension in topologie.extensions:
            assert extension["qualifiable_comment"], topologie.identifiant


def test_aucune_extension_ne_porte_une_estimation_de_delai(matrice) -> None:
    """🔴 Le cadrage P0 : « les extensions sont qualifiees sans estimation ni
    fabrication ». Un delai invente dans un referentiel devient un engagement."""
    interdits = ("jours-homme", "jour-homme", "semaines de travail", "sprint")
    for topologie in matrice.topologies:
        for extension in topologie.extensions:
            texte = json.dumps(extension, ensure_ascii=False).lower()
            for mot in interdits:
                assert mot not in texte, (topologie.identifiant, mot)


# --------------------------------------------------------------------------
# Le contrat publie
# --------------------------------------------------------------------------


def test_le_schema_publie_et_le_chargeur_declarent_les_MEMES_domaines() -> None:
    """🔴 Le controle qui garde le contrat.

    Ce depot n a aucune dependance d execution : il ne peut pas valider son
    schema avec une bibliotheque. Le schema est donc publie POUR LES
    CONSOMMATEURS, et la porte est le chargeur. ⚠ Un schema qui s ecarterait du
    chargeur serait pire qu absent -- un consommateur le croirait.
    """
    schema = json.loads(CONTRAT.read_text(encoding="utf-8"))
    topologie = schema["$defs"]["topologie"]["properties"]
    qualification = topologie["etat_de_qualification"]["properties"]
    donnee = topologie["donnees"]["items"]["properties"]
    references = topologie["references"]["properties"]

    assert tuple(qualification["etat"]["enum"]) == ETATS
    assert tuple(qualification["niveau_de_preuve"]["enum"]) == tuple(NIVEAUX_DE_PREUVE)
    assert tuple(donnee["origine"]["enum"]) == ORIGINES
    assert tuple(donnee["provenance"]["enum"]) == PROVENANCES
    assert tuple(donnee["disponibilite"]["enum"]) == DISPONIBILITES
    assert tuple(references["role"]["enum"]) == tuple(ROLES_DE_RATTACHEMENT)
    assert tuple(schema["$defs"]["etat_de_preuve"]["enum"]) == ETATS_DE_PREUVE
    assert tuple(topologie["preuves"]["required"]) == FACETTES_DE_PREUVE
    # Les champs du registre sont interdits par le schema ET par le chargeur.
    interdits = {
        next(iter(clause["required"]))
        for clause in schema["$defs"]["topologie"]["not"]["anyOf"]
    }
    assert interdits == set(CHAMPS_DU_REGISTRE)


def test_l_exemple_valide_charge(capacites_declarees: frozenset[str]) -> None:
    matrice = charger(
        EXEMPLES / "valides", capacites_declarees, SOURCES_D_EXEMPLE, SOURCES_D_EXEMPLE
    )
    assert len(matrice.topologies) == 2
    assert matrice.decomptes()["demontrees_en_reel"] == 1
    assert matrice.decomptes()["refus_demontres"] == 1


#: Chaque contre-exemple, et le FRAGMENT que le refus doit porter.
#:
#: 🔴 Exiger le fragment, et pas seulement la levee : un chargeur qui refuse
#: sans nommer ce qui manque oblige a relire le chargeur, et c est exactement le
#: defaut que la porte du registre a paye quatre fois.
CONTRE_EXEMPLES: tuple[tuple[str, str], ...] = (
    ("e2-sans-phase-soumise", "sans AUCUNE phase soumise"),
    ("non-teste-citant-un-releve", "ne peut pas s adosser a une execution"),
    ("non-supporte-e2-sans-refus-eprouve", "sans refus eprouve sur un appel reel"),
    ("phase-inexistante", "est ABSENTE de"),
    ("temoin-sur-un-dry-run", "est un `dry_run`"),
    ("capacite-inventee", "absentes du registre"),
    ("role-en-desaccord-avec-l-etat", "annonce comme exercee une capacite"),
    ("champ-du-registre", "porte des champs du REGISTRE"),
    ("marqueur-reglementaire", "marqueur reglementaire"),
    ("niveau-e3", "exige une reproduction par un TIERS"),
    ("integration-collectee-absente-de-la-matrice", "absentes de la matrice"),
    ("version-d-hote-derivee", "a derive de son manifeste"),
    ("absence-qui-parait-disponible", "parait disponible devient un zero"),
    ("persistance-sans-relecture", "seule la relecture l etablit"),
    ("verification-autonome-pretendue", "sans relever de contrat RGC"),
    # 🔴 Ajoute le 2026-12-03 : jusque-la la porte ne verifiait que la
    # PRESENCE du champ `verification_rgc`. Un relevé cite dont un critere
    # ECHOUE la franchissait -- un champ present ne tient rien.
    ("verification-rgc-aux-criteres-en-echec", "qualification de complaisance"),
    ("perimetre-vide", "se lit comme un etat general"),
    ("identifiants-en-double", "identifiants en double"),
    ("facette-de-preuve-manquante", "hors du domaine ferme"),
)


@pytest.mark.parametrize(("nom", "fragment"), CONTRE_EXEMPLES)
def test_chaque_contre_exemple_est_refuse_en_NOMMANT_le_defaut(
    nom: str, fragment: str, capacites_declarees: frozenset[str]
) -> None:
    with pytest.raises(MatriceRefusee) as leve:
        charger(
            EXEMPLES / "invalides" / nom,
            capacites_declarees,
            SOURCES_D_EXEMPLE,
            SOURCES_D_EXEMPLE,
        )
    assert fragment in str(leve.value), (nom, str(leve.value))


def test_tout_contre_exemple_present_sur_le_disque_est_EPROUVE() -> None:
    """⚠ Le controle qui garde les contre-exemples : un repertoire ajoute et non
    inscrit dans la table ne serait jamais charge, et personne ne le saurait."""
    sur_le_disque = {d.name for d in (EXEMPLES / "invalides").iterdir() if d.is_dir()}
    eprouves = {nom for nom, _ in CONTRE_EXEMPLES}
    assert sur_le_disque == eprouves, sur_le_disque ^ eprouves


def test_une_integration_declaree_SANS_topologie_fait_refuser(
    tmp_path: Path, capacites_declarees: frozenset[str]
) -> None:
    """🔴 Une lacune doit se voir. C est la meme regle que « la CI refuse un
    domaine vide » du registre : une integration declaree que nulle topologie ne
    decrit ferait croire la matrice complete."""
    import shutil

    shutil.copytree(SOURCES_D_EXEMPLE, tmp_path / "sources")
    # Le manifeste d une seconde integration, collecte ET declare, sans topologie.
    manifeste = {
        "slug": "litellm",
        "runtime": "python",
        "evidence": {"level": "e2"},
        "compatibility": {"target": {"verified": "1.111.0"}},
    }
    chemin = tmp_path / "sources" / "manifestes" / "litellm.manifeste.json"
    octets = json.dumps(manifeste, ensure_ascii=False, indent=1).encode("utf-8")
    chemin.write_bytes(octets)
    fiche = json.loads(
        (tmp_path / "sources" / "PROVENANCE.json").read_text(encoding="utf-8")
    )
    fiche["manifestes"].append(
        {
            "fichier": "manifestes/litellm.manifeste.json",
            "sorte": "transcription_json",
            "sha256": hashlib.sha256(octets).hexdigest(),
            "octets": len(octets),
            "etablit": "une lecture",
            "n_etablit_pas": "rien",
        }
    )
    (tmp_path / "sources" / "PROVENANCE.json").write_text(
        json.dumps(fiche, ensure_ascii=False), encoding="utf-8"
    )

    brut = json.loads((EXEMPLES / "valides" / "topologies.json").read_text(encoding="utf-8"))
    brut["integrations"].append(
        {
            "slug": "litellm",
            "hote": "litellm",
            "runtime": "python",
            "hote_verifie": "1.111.0",
            "niveau_declare": "e2",
        }
    )
    (tmp_path / "topologies.json").write_text(
        json.dumps(brut, ensure_ascii=False), encoding="utf-8"
    )

    with pytest.raises(MatriceRefusee) as leve:
        charger(
            tmp_path, capacites_declarees, tmp_path / "sources", SOURCES_D_EXEMPLE
        )
    assert "aucune topologie" in str(leve.value)


def test_une_empreinte_de_source_qui_ne_correspond_PAS_fait_refuser(
    tmp_path: Path, capacites_declarees: frozenset[str]
) -> None:
    """🔴 Resoudre d abord et verifier ensuite, ce serait faire confiance a des
    octets dont on n a pas etabli qu ils sont les bons. Une phase resolue contre
    de mauvais octets est PIRE qu une phase non resolue : elle a l air tenue."""
    import shutil

    altere = tmp_path / "sources"
    shutil.copytree(SOURCES_D_EXEMPLE, altere)
    cible = altere / "preuves" / "n8n.e2_qualification_20261201T183549Z.json"
    charge = json.loads(cible.read_text(encoding="utf-8"))
    charge["billed_observations"] = 400
    cible.write_text(json.dumps(charge, ensure_ascii=False), encoding="utf-8")

    with pytest.raises(MatriceRefusee) as leve:
        charger(EXEMPLES / "valides", capacites_declarees, altere, altere)
    assert "ne porte pas l empreinte declaree" in str(leve.value) or "octets" in str(
        leve.value
    )


def test_la_derogation_d_index_se_dissout_quand_l_index_porte_le_fichier(
    tmp_path: Path, capacites_declarees: frozenset[str]
) -> None:
    """🟢 Une derogation qui ne se dissout pas toute seule se perd.

    Les topologies n8n invoquent `lacune_d_index` parce que l index des tests est
    anterieur a la fusion de leurs cas TypeScript. Le jour ou l index les porte,
    le chargeur doit REFUSER la derogation et exiger le temoin.
    """
    import shutil

    temoins = tmp_path / "temoins"
    (temoins / "index").mkdir(parents=True)
    shutil.copytree(SOURCES_D_EXEMPLE, tmp_path / "sources")
    index = {
        "document": "index-des-tests",
        "schema_version": 1,
        "composant": "integrations",
        "cas": [
            {"fichier": "integrations/n8n/test/decide.test.ts", "nom": "refuse an estimate"}
        ],
    }
    (temoins / "index" / "tests-integrations.json").write_text(
        json.dumps(index, ensure_ascii=False), encoding="utf-8"
    )

    with pytest.raises(MatriceRefusee) as leve:
        charger(
            EXEMPLES / "valides", capacites_declarees, tmp_path / "sources", temoins
        )
    assert "La lacune est comblee" in str(leve.value)
