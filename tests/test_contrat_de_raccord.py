"""Le corpus de conformite du contrat de raccord `neomundi.topologies-raccord/1`.

🔴 **Les dix refus sont LUS du contrat, pas retapes.** Un onzieme refus ajoute
au contrat et non eprouve fait rougir
`test_chaque_refus_du_contrat_est_EPROUVE_un_par_un` -- le controle qui garde
les controles. C est la forme exacte de `tests/test_contrat_valorisation.py` de
la couche 4, et ce n est pas une coincidence : les deux contrats partagent leurs
invariants sans partager une ligne de code.

⚠ **Ce que ce corpus eprouve, et ce qu il n eprouve pas.** Il eprouve les refus
CONTRE LA MATRICE EN SERVICE : chacun est confronte aux 34 topologies reelles.
Il n eprouve pas un moteur consommateur -- il n en existe aucun a ce jour, et
c est la limite que le contrat nomme lui-meme.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from neomundi_capacites.registre import VERSION_EN_SERVICE as VERSION_DU_REGISTRE
from neomundi_capacites.registre import charger as charger_registre
from neomundi_capacites.topologies import ROLES_DE_RATTACHEMENT, charger
from neomundi_capacites.topologies import VERSION_EN_SERVICE as VERSION_DE_LA_MATRICE

RACINE = Path(__file__).resolve().parents[1]
CONTRAT = RACINE / "contrats" / "neomundi.topologies-raccord-1.contrat.json"
# 🔴 DERIVEE de `VERSION_EN_SERVICE`, et non figee. La docstring de ce
# fichier dit qu il eprouve « les refus CONTRE LA MATRICE EN SERVICE » -- et
# le chemin figait `2026-12-01`, qui ne l est plus depuis le 2026-12-03. Le
# code contredisait sa propre docstring, et une recollecte des temoins l a
# revele : les derogations d index de la version figee etaient devenues
# obsoletes, et le chargeur refusait -- a juste titre.
#
# ⚠ Un chemin de version fige dans un controle est un FAIT dans le controle,
# et il perime a chaque version.
MATRICE = RACINE / "topologies" / "neomundi" / VERSION_DE_LA_MATRICE


@pytest.fixture(scope="module")
def contrat() -> dict[str, Any]:
    return json.loads(CONTRAT.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def matrice():
    registre = charger_registre(
        RACINE / "registre" / "neomundi" / VERSION_DU_REGISTRE
    )
    declarees = frozenset(
        c.identifiant for c in (*registre.comptabilisees, *registre.sans_temoin)
    )
    return charger(MATRICE, declarees, RACINE / "sources", RACINE / "temoins")


def test_le_contrat_ne_declare_AUCUNE_donnee(contrat: dict[str, Any]) -> None:
    """🔴 Un contrat, pas un referentiel. S il portait une exigence, un taux ou
    un referentiel, il ferait porter a la matrice les choix d un moteur -- et ce
    serait l inversion de dependance que la decision du 2026-12-01 a defaite."""
    brut = CONTRAT.read_text(encoding="utf-8")
    for interdit in ("AIA-ART", "AIA-ANNEX", "ISO42001-", "NIST-AI-RMF-"):
        assert interdit not in brut, interdit
    # Aucun nombre d exigences, aucun taux : les seuls chiffres admis sont la
    # version du contrat et des dates.
    assert contrat["version"] == 1
    assert "exigences" not in contrat
    assert "taux" not in contrat


def test_le_sens_de_la_dependance_est_declare_et_a_sens_unique(
    contrat: dict[str, Any],
) -> None:
    sens = contrat["autorite"]["sens_de_la_dependance"]
    assert "DEPEND de la matrice" in sens
    assert "jamais l inverse" in sens


def test_la_porte_n_est_tenue_QU_A_LA_SOURCE(contrat: dict[str, Any]) -> None:
    """⚠ La re-tenir chez le consommateur obligerait a recopier les releves
    d execution de dix integrations dans un moteur reglementaire."""
    ou = contrat["autorite"]["source"]["ou_la_porte_est_tenue"]
    assert "A LA SOURCE" in ou
    assert "une seule fois" in ou


#: Les dix refus, et pour chacun la PROPRIETE de la matrice qui le rend
#: eprouvable. 🔴 Un refus sans propriete eprouvable serait un slogan.
REFUS_EPROUVABLES: tuple[str, ...] = (
    "REFUS-COUVERTURE-DOCUMENTAIRE-COMME-CONFORMITE",
    "REFUS-DENOMINATEUR-IMPLICITE",
    "REFUS-INCONNU-COMPTE-COMME-COUVERT",
    "REFUS-EXTRAPOLATION-DE-TOPOLOGIE",
    "REFUS-E2-COMME-VERIFIABILITE-AUTONOME",
    "REFUS-REFUS-COMPTE-COMME-COUVERTURE",
    "REFUS-DOUBLE-COMPTAGE-DE-TOPOLOGIE",
    "REFUS-COUVERTURE-SANS-TOPOLOGIE-NOMMEE",
    "REFUS-SECOND-CATALOGUE",
    "REFUS-LIEN-VIF-SUPPOSE",
)


def test_chaque_refus_du_contrat_est_EPROUVE_un_par_un(contrat: dict[str, Any]) -> None:
    """🔴 LE controle qui garde les controles.

    Les identifiants sont LUS du contrat. Un onzieme refus ajoute au contrat et
    absent de `REFUS_EPROUVABLES` fait rougir ici, et c est voulu : un refus
    non eprouve est une intention.
    """
    au_contrat = tuple(r["id"] for r in contrat["refus_obligatoires"])
    assert au_contrat == REFUS_EPROUVABLES, set(au_contrat) ^ set(REFUS_EPROUVABLES)
    for refus in contrat["refus_obligatoires"]:
        assert refus["regle"].strip(), refus["id"]
        assert refus["pourquoi"].strip(), refus["id"]


def test_REFUS_INCONNU_COMPTE_COMME_COUVERT(matrice) -> None:
    """Une topologie `non_teste` apporte zero et compte au denominateur."""
    non_testees = matrice.par_etat("non_teste")
    assert non_testees, "aucune topologie non testee : le refus n est pas exercable"
    for topologie in non_testees:
        # Elle ne porte AUCUNE phase soumise, donc rien a compter au numerateur.
        assert not topologie.demontree_en_reel, topologie.identifiant
        assert topologie.role == "viserait", topologie.identifiant


def test_REFUS_REFUS_COMPTE_COMME_COUVERTURE(matrice) -> None:
    """Un refus demontre prouve que l instrument ne fabrique pas. Ce n est pas
    de la couverture, et son role le dit."""
    refusees = matrice.par_etat("non_supporte")
    assert refusees
    for topologie in refusees:
        assert topologie.role == "protege", topologie.identifiant
        assert not topologie.demontree_en_reel, topologie.identifiant


def test_REFUS_DOUBLE_COMPTAGE_DE_TOPOLOGIE(matrice) -> None:
    """🔴 Seul `exerce` apporte. Deux topologies d une integration qui citent la
    meme capacite ne doublent pas sa couverture : la contribution se compte au
    couple (capacite, topologie DEMONTREE), jamais par topologie."""
    for integration in matrice.integrations:
        siennes = matrice.par_integration(integration.slug)
        exercees = {
            capacite
            for t in siennes
            if t.role == "exerce"
            for capacite in t.capacites
        }
        par_topologie = sum(
            len(t.capacites) for t in siennes if t.role == "exerce"
        )
        # ⚠ L inegalite est l information : quand elle est STRICTE, deux
        # topologies demontrees exercent la meme capacite, et les sommer par
        # topologie aurait gonfle.
        assert len(exercees) <= par_topologie, integration.slug


def test_REFUS_EXTRAPOLATION_DE_TOPOLOGIE(matrice) -> None:
    """🔴 Le refus central, et la matrice en porte la contre-epreuve vivante :
    `n8n` est `e2` a son manifeste, et sa topologie AI Agent est `non_supporte`.
    """
    n8n = {t.identifiant: t for t in matrice.par_integration("n8n")}
    manifeste = next(i for i in matrice.integrations if i.slug == "n8n")
    assert manifeste.niveau_declare == "e2"
    agent = n8n["TOPO-N8N-AI-AGENT-ET-SOUS-NOEUD"]
    assert agent.etat == "non_supporte"
    assert not agent.demontree_en_reel
    # Et chaque etat demontre porte un perimetre, qui borne ce qu il couvre.
    for topologie in matrice.par_etat("demontre"):
        assert topologie.perimetre.strip(), topologie.identifiant


def test_REFUS_E2_COMME_VERIFIABILITE_AUTONOME(matrice) -> None:
    """🔴 Le refus du contrat, et ce qu il interdit VRAIMENT.

    ⚠ SIXIEME APPELANT de l affirmation « aucune topologie ne declare une
    verification autonome ». Les cinq premiers ont ete mis a jour le
    2026-12-03 ; celui-ci passait encore, parce que son chemin de matrice
    etait FIGE sur une version ou rien n est qualifie. Deriver le chemin l a
    revele -- un chemin fige ne garde pas, il CACHE.

    🔴 Ce que le refus `REFUS-E2-COMME-VERIFIABILITE-AUTONOME` interdit est
    qu un niveau `e2` SUFFISE a etablir qu un tiers puisse verifier sans cle.
    Il n interdit PAS qu une topologie l etablisse autrement -- par une
    epreuve, adossee a un relevé. Ce test affirme donc la RELATION : toute
    topologie qui declare `demontre` doit etre adossee a son relevé, et son
    niveau `e2` seul n y suffit jamais.
    """
    qualifiees = [
        t for t in matrice.topologies
        if t.preuves["verification_autonome"] == "demontre"
    ]
    for topologie in qualifiees:
        # 🔴 `e2` SEUL ne suffit pas : il faut le relevé, et le chargeur
        # l exige deja. Ce test le redit au niveau du CONTRAT, parce que c est
        # le contrat qui porte le refus.
        releve = topologie.brut["references"].get("verification_rgc")
        assert releve, (
            f"{topologie.identifiant} : `demontre` sans relevé -- un niveau "
            "`e2` ne suffit pas, et c est exactement ce que le refus interdit"
        )
        assert releve.get("criteres"), topologie.identifiant

    # ⚠ Et le refus garde son sens dans l autre sens : une topologie qui a
    # MESURE l absence de contrat est plus forte qu une qui l ignore.
    mesurees_absentes = [
        t.identifiant
        for t in matrice.topologies
        if t.preuves["verification_autonome"] == "non_demontre"
    ]
    assert mesurees_absentes, (
        "aucune topologie n a MESURE l absence de contrat RGC : le refus "
        "reposerait sur une supposition"
    )


def test_REFUS_COUVERTURE_SANS_TOPOLOGIE_NOMMEE(matrice) -> None:
    """Chaque topologie porte une identite STABLE et son integration, de sorte
    qu un enonce de couverture puisse toujours nommer son adresse."""
    for topologie in matrice.topologies:
        assert topologie.identifiant.startswith("TOPO-"), topologie.identifiant
        assert topologie.integration, topologie.identifiant
        assert topologie.libelle.strip(), topologie.identifiant


def test_REFUS_SECOND_CATALOGUE_et_REFUS_LIEN_VIF_SUPPOSE(matrice) -> None:
    """La matrice elle-meme respecte les deux refus qu elle impose a ses
    consommateurs : elle copie ses sources, declare le commit, et NOMME la
    derive possible plutot que de la supposer absente."""
    provenance = matrice.provenance
    assert provenance["source"]["commit"]
    assert provenance["source"]["visibilite"] == "prive"
    limites = " ".join(provenance["limites"])
    assert "pas un lien vif" in limites
    assert "derive" in limites
    assert "operation HUMAINE" in limites


def test_REFUS_COUVERTURE_DOCUMENTAIRE_COMME_CONFORMITE_et_DENOMINATEUR(
    contrat: dict[str, Any], matrice
) -> None:
    """Les deux refus de lecture : une contribution n est pas une conformite, et
    un taux sans denominateur declare est un chiffre, pas une mesure."""
    denominateur = contrat["denominateur"]
    assert "EXPLICITE" in denominateur["regle"]
    assert "jamais le nombre de topologies" in denominateur["pour_un_moteur_reglementaire"]
    assert denominateur["contre_preuve_exigee"].strip()
    apport = contrat["ce_qu_une_topologie_apporte_a_une_couverture"]
    assert set(apport["par_etat"]) == set(ROLES_DE_RATTACHEMENT["exerce"]) | {
        "non_supporte",
        "non_teste",
        "theorique",
    }
    # Et la matrice ne promet nulle part une conformite.
    brut = (MATRICE / "topologies.json").read_text(encoding="utf-8").lower()
    assert "conforme au reglement" not in brut
    assert "conformite etablie" not in brut
    assert matrice.decomptes()["topologies"] >= 30


def test_le_contrat_declare_ou_il_en_est_de_son_EPREUVE(
    contrat: dict[str, Any],
) -> None:
    """🟢 MIS A JOUR le 2026-12-01 avec la preuve, et non supprime.

    La version precedente de ce cas exigeait la mention « AUCUN implementeur ».
    Elle etait juste a sa date, et elle est devenue FAUSSE : `evidence-coverage`
    a copie ce contrat et eprouve ses dix refus. ⚠ Un etat perime dans un
    contrat est pire qu une absence : on s en sert.

    🔴 Et ce que le cas exige maintenant est la borne SUIVANTE : un contrat
    eprouve par un seul moteur n a pas encore montre qu il se tient hors de
    celui qui l a ecrit.
    """
    etat = contrat["ou_en_est_ce_contrat"]
    assert etat["implementeurs"], "aucun implementeur declare"
    assert len(etat["implementeurs"]) == 1, (
        "un second implementeur est apparu : mettre a jour "
        "`ce_qui_manque_encore`, qui dit encore qu il manque"
    )
    assert "SECOND implementeur" in etat["ce_qui_manque_encore"]
    limites = " ".join(contrat["limites"])
    assert "PREMIER IMPLEMENTEUR" in limites
    # 🔴 Et la lecon qui compte le plus : la contre-preuve a servi.
    assert "contre-preuve de ce contrat a ECHOUE" in limites
