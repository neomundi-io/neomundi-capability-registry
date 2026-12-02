"""Le registre canonique des capacites NeoMundi, et sa porte.

## 🔴 Pourquoi un paquet SEPARE de tout moteur produit

Ce registre est un **actif transversal**. Il decrit ce que NeoMundi sait faire,
independamment de tout referentiel reglementaire.

La premiere version vivait dans le paquet du moteur de couverture reglementaire.
C etait un **defaut d architecture**, et pas un detail de rangement : un futur
produit ISO, un agent DevRel ou un calculateur commercial auraient du installer
le moteur EU AI Act pour savoir ce que NeoMundi sait faire. **La dependance
allait a l envers.**

Ici, le registre ne depend de **rien** -- ni d un referentiel, ni d un moteur,
ni d une bibliotheque tierce. Ce sont les produits qui en dependent.

## La porte, et pourquoi elle est dans le code

**Aucune capacite comptabilisee sans temoin resolvable.**

1. chaque temoin est **resolu** contre les artefacts copies sous `temoins/` ;
2. un temoin qui ne resout pas fait **refuser le chargement**, en le nommant ;
3. une capacite **sans aucun temoin** est chargee, **listee**, et **non
   comptabilisee**.

⚠ Le point 3 n est pas une tolerance : c est la raison d etre du registre. Une
capacite inexistante qu on n ecrit pas disparait du raisonnement, et l absence
cesse de se voir. Quatre capacites sont inscrites **pour** se voir, dont
« analyser les donnees de surveillance » et « etablir une conservation ».

## Ce qu un temoin etablit, et ce qu il n etablit pas

Le chargeur **exige** les deux champs. Un temoin etablit toujours moins que ce
qu on aimerait lui faire dire :

| sorte | etablit | n etablit **jamais** |
|---|---|---|
| `contrat_servi` | la surface existe au contrat **servi** | qu une observation la renseigne |
| `cas_de_conformite` | un comportement est specifie | que le paquet **distribue** le passe |
| `test` | une propriete est **surveillee** | que le test soit **vert** |

🔴 Il n existe PAS de sorte `document`. Un document qui affirme une capacite
n en est pas le temoin -- c est `EVPACK-028`, ou un module affirmait son
independance dans sa propre documentation sans l avoir.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

#: Racine des temoins copies et indexes.
RACINE_TEMOINS: Path = Path(__file__).resolve().parents[2] / "temoins"

#: 🔴 LA VERSION EN SERVICE, declaree UNE fois.
#:
#: ⚠ Avant, le chemin de version etait recopie dans huit etapes de CI et deux
#: scripts. Une migration obligeait donc a retrouver dix endroits, et en oublier
#: un aurait charge l ANCIENNE version en silence -- un registre qui parait
#: simplement plus modeste. La version vit ici, et nulle part ailleurs.
VERSION_EN_SERVICE: str = "2026-12-02"

#: Les versions encore chargeables. 🔴 L ancienne RESTE : une preuve ne se
#: modifie pas retroactivement, et un consommateur qui cite un commit ou la
#: version 2026-12-01 etait servie doit pouvoir la relire.
VERSIONS_CHARGEABLES: tuple[str, ...] = ("2026-12-01", "2026-12-02")


def racine_en_service() -> Path:
    """Le repertoire de la version en service."""
    return Path(__file__).resolve().parents[2] / "registre" / "neomundi" / VERSION_EN_SERVICE

#: 🔴 Domaine FERME des sortes de temoin. Pas de `document`.
TYPES_DE_TEMOIN: tuple[str, ...] = ("contrat_servi", "cas_de_conformite", "test")

#: Les treize domaines fonctionnels. ⚠ Ce ne sont PAS des couches : un domaine
#: peut traverser plusieurs composants, et un composant servir plusieurs
#: domaines. Le decoupage suit la QUESTION qu on pose au registre.
DOMAINES: tuple[str, ...] = (
    "api",
    "moteur_de_mesure",
    "evaluateurs",
    "station",
    "sdk",
    "mcp",
    "integrations",
    "evidence_engine",
    "verificateur",
    "control_tower",
    "tracabilite",
    "conservation",
    "provenance",
)

#: Niveau de qualification, domaine FERME.
#:
#: ⚠ `non_qualifie` n est pas un echec : c est l etat exact d une capacite que
#: rien ne temoigne. Il entraine la non-comptabilisation, et c est voulu.
QUALIFICATIONS: tuple[str, ...] = (
    "qualifie_sur_contrat_servi",
    "qualifie_par_cas_fige",
    "qualifie_par_test",
    "non_qualifie",
)

#: Possibilite d automatisation, domaine FERME.
AUTOMATISATIONS: tuple[str, ...] = (
    "automatique",
    "outille",
    "operation_humaine",
    "non_automatisable",
)

#: 🔴 Voie de production, domaine FERME -- ce qui doit EXISTER pour que le
#: temoin d une capacite soit producible pour un client donne.
#:
#: ⚠ Ce n est PAS le `domaine`, et confondre les deux aurait ete faux deux fois :
#: `CAP-PROTO-CHAINE-SANS-NOMMER-DE-DATASET` est de domaine `station` mais vient
#: du protocol-runner, et `CAP-SDK-MESURER-SANS-JAMAIS-LEVER` est de domaine
#: `sdk` alors que sa voie est celle d un CONNECTEUR. Le domaine suit « la
#: QUESTION qu on pose au registre » ; la voie suit la PRODUCTION.
#:
#: 🔴 Et elle n est pas deduite du champ `composant` : une recherche textuelle
#: sur de l instrumentation ne conclut pas -- c est la lecon payee sur CrewAI,
#: ou trois conclusions tirees d un `grep` se sont revelees fausses. La voie est
#: DECLAREE, capacite par capacite, lue sur `sait_faire`, `donnees_exploitees`
#: et `preuves_produites`.
VOIES_DE_PRODUCTION: tuple[str, ...] = (
    "moteur_de_mesure",
    "connecteur",
    "campagne",
    "assemblage_de_dossier",
    "verification_de_dossier",
    "surface_de_lecture",
    "exploitation_de_plateforme",
    "aucune",
)

#: 🔴 La voie des capacites SANS TEMOIN, et d elles seules. Un controle l exige
#: dans les DEUX sens : une capacite temoignee ne peut pas porter `aucune`, et
#: une absence ne peut pas porter autre chose.
VOIE_DES_ABSENCES: str = "aucune"

#: 🔴 A partir de cette version du schema, la voie est EXIGEE.
#:
#: ⚠ En dessous, elle est absente et c est DIT : le chargeur rend `None`, et
#: `Registre.voies_declarees` vaut `False`. Un consommateur qui lirait `None`
#: comme « aucune voie » conclurait qu aucune capacite n est producible.
SCHEMA_EXIGEANT_LA_VOIE: int = 2

#: 🔴 Marqueurs d un rattachement reglementaire. Leur presence dans une
#: capacite est REFUSEE : ce registre est transversal, et un identifiant
#: d exigence y aurait tranche la couverture avant de l avoir instruite.
MARQUEURS_REGLEMENTAIRES: tuple[str, ...] = (
    "AIA-ART",
    "AIA-ANNEX",
    "ISO42001-",
    "NIST-AI-RMF-",
)


class RegistreRefuse(Exception):
    """Le registre est absent, incoherent, ou porte un temoin qui ne resout pas."""


@dataclass(frozen=True)
class Temoin:
    """Un temoin resolu, avec ce qu il etablit et ce qu il n etablit pas."""

    type: str
    reference: str
    composant: str
    etablit: str
    n_etablit_pas: str


@dataclass(frozen=True)
class Capacite:
    """Une capacite technique, et les temoins qui la tiennent."""

    identifiant: str
    libelle: str
    domaine: str
    composant: str
    sait_faire: str
    donnees_exploitees: str
    resultats: str
    preuves_produites: str
    qualification: str
    automatisation: str
    #: 🔴 `None` UNIQUEMENT pour un registre de schema anterieur a
    #: `SCHEMA_EXIGEANT_LA_VOIE`. ⚠ `None` n est pas `aucune` : le premier dit
    #: « ce registre ne le declare pas », le second « rien ne la produit ».
    voie_de_production: str | None
    dependances: tuple[str, ...]
    temoins: tuple[Temoin, ...]
    limites: tuple[str, ...]
    brut: dict[str, Any] = field(repr=False, default_factory=dict)

    @property
    def comptabilisee(self) -> bool:
        """🔴 La porte, en une ligne : pas de temoin, pas de comptage."""
        return bool(self.temoins)


@dataclass(frozen=True)
class Registre:
    """Le registre charge, separe en ce qui compte et ce qui ne compte pas."""

    registre_version: str
    comptabilisees: tuple[Capacite, ...]
    sans_temoin: tuple[Capacite, ...]
    provenance: dict[str, Any]
    #: La version du schema du fichier charge.
    schema_version: int = 1

    @property
    def voies_declarees(self) -> bool:
        """🔴 Ce registre declare-t-il les voies de production ?

        ⚠ A lire AVANT d interpreter une voie. Un consommateur qui prendrait
        `None` pour `aucune` conclurait qu aucune capacite n est producible --
        et un zero se lit comme un resultat.
        """
        return self.schema_version >= SCHEMA_EXIGEANT_LA_VOIE

    def par_voie(self, voie: str) -> tuple[Capacite, ...]:
        if voie not in VOIES_DE_PRODUCTION:
            msg = (
                f"voie {voie!r} hors du domaine ferme "
                f"({', '.join(VOIES_DE_PRODUCTION)})"
            )
            raise RegistreRefuse(msg)
        return tuple(
            c
            for c in (*self.comptabilisees, *self.sans_temoin)
            if c.voie_de_production == voie
        )

    @property
    def total_declare(self) -> int:
        return len(self.comptabilisees) + len(self.sans_temoin)

    def par_domaine(self, domaine: str) -> tuple[Capacite, ...]:
        if domaine not in DOMAINES:
            msg = f"domaine {domaine!r} hors du domaine ferme ({', '.join(DOMAINES)})"
            raise RegistreRefuse(msg)
        return tuple(c for c in self.comptabilisees if c.domaine == domaine)

    def capacite(self, identifiant: str) -> Capacite:
        for entree in (*self.comptabilisees, *self.sans_temoin):
            if entree.identifiant == identifiant:
                return entree
        msg = f"capacite {identifiant!r} absente du registre"
        raise RegistreRefuse(msg)

    def decomptes(self) -> dict[str, Any]:
        """Les effectifs, et ils se conservent."""
        par_domaine = {
            d: len(self.par_domaine(d))
            for d in DOMAINES
            if self.par_domaine(d)
        }
        par_qualification: dict[str, int] = {}
        par_automatisation: dict[str, int] = {}
        for capacite in self.comptabilisees:
            par_qualification[capacite.qualification] = (
                par_qualification.get(capacite.qualification, 0) + 1
            )
            par_automatisation[capacite.automatisation] = (
                par_automatisation.get(capacite.automatisation, 0) + 1
            )
        return {
            "declarees": self.total_declare,
            "comptabilisees": len(self.comptabilisees),
            "sans_temoin": len(self.sans_temoin),
            "temoins_resolus": sum(len(c.temoins) for c in self.comptabilisees),
            "par_domaine": dict(sorted(par_domaine.items())),
            "par_qualification": dict(sorted(par_qualification.items())),
            "par_automatisation": dict(sorted(par_automatisation.items())),
            "voies_declarees": self.voies_declarees,
            "par_voie_de_production": {
                v: len(self.par_voie(v))
                for v in VOIES_DE_PRODUCTION
                if self.voies_declarees and self.par_voie(v)
            },
        }


def _exiger(condition: bool, message: str) -> None:
    if not condition:
        raise RegistreRefuse(message)


def _pointeur(document: Any, pointeur: str) -> Any:
    """Resoudre un pointeur JSON, ou rendre `None`.

    ⚠ L echappement RFC 6901 est applique : `~1` pour `/`, `~0` pour `~`.
    Sans lui, un pointeur vers une cle portant une barre oblique ne resoudrait
    jamais, et l absence se lirait comme une faute du registre.
    """
    courant = document
    for segment in pointeur.lstrip("/").split("/"):
        cle = segment.replace("~1", "/").replace("~0", "~")
        if not isinstance(courant, dict) or cle not in courant:
            return None
        courant = courant[cle]
    return courant


class _Resolveur:
    """Charge les temoins une fois, et resout une reference."""

    def __init__(self, racine: Path) -> None:
        fiche = racine / "PROVENANCE.json"
        _exiger(fiche.is_file(), f"provenance des temoins absente : {fiche}")
        self.provenance: dict[str, Any] = json.loads(fiche.read_text(encoding="utf-8"))

        # 🔴 Les empreintes declarees sont verifiees AVANT toute resolution.
        # Resoudre d abord, ce serait faire confiance a des octets dont on n a
        # pas encore etabli qu ils sont les bons.
        self._documents: dict[str, Any] = {}
        for source in self.provenance.get("sources") or []:
            for artefact in source.get("artefacts") or []:
                nom = str(artefact["fichier"])
                cible = racine / nom
                _exiger(cible.is_file(), f"temoin absent : {cible}")
                octets = cible.read_bytes()
                obtenue = hashlib.sha256(octets).hexdigest()
                _exiger(
                    obtenue == str(artefact["sha256"]),
                    f"{nom} ne porte pas l empreinte declaree -- attendue "
                    f"{artefact['sha256']}, obtenue {obtenue}",
                )
                _exiger(
                    len(octets) == int(artefact["octets"]),
                    f"{nom} pese {len(octets)} octets, la provenance en declare "
                    f"{artefact['octets']}",
                )
                self._documents[nom] = json.loads(octets.decode("utf-8"))

        self._cas: dict[str, set[str]] = {}
        self._tests: dict[str, set[tuple[str, str]]] = {}
        for nom, charge in self._documents.items():
            if charge.get("document") == "index-des-cas-de-conformite":
                composant = nom.removeprefix("index/conformite-").removesuffix(".json")
                self._cas[composant] = {str(c["id"]) for c in charge.get("cas") or []}
            elif charge.get("document") == "index-des-tests":
                self._tests[str(charge["composant"])] = {
                    (str(c["fichier"]), str(c["nom"])) for c in charge.get("cas") or []
                }

    def resoudre(self, capacite: str, temoin: dict[str, Any]) -> Temoin:
        """Resoudre un temoin, ou refuser en nommant ce qui manque."""
        genre = str(temoin.get("type"))
        _exiger(
            genre in TYPES_DE_TEMOIN,
            f"{capacite} : sorte de temoin {genre!r} hors du domaine ferme "
            f"({', '.join(TYPES_DE_TEMOIN)}). 🔴 Il n existe PAS de sorte "
            "`document` : un document qui affirme une capacite n en est pas le "
            "temoin.",
        )
        for champ in ("etablit", "n_etablit_pas"):
            _exiger(
                bool(str(temoin.get(champ) or "").strip()),
                f"{capacite} : temoin {genre} sans {champ!r}. Un temoin qui ne "
                "dit pas ce qu il n etablit pas sera surlu.",
            )
        etablit = str(temoin["etablit"])
        nepas = str(temoin["n_etablit_pas"])

        if genre == "contrat_servi":
            fichier = str(temoin.get("fichier"))
            pointeur = str(temoin.get("pointeur"))
            document = self._documents.get(fichier)
            _exiger(
                document is not None,
                f"{capacite} : le temoin cite {fichier!r}, qui n est pas un "
                f"temoin collecte ({len(self._documents)} collectes)",
            )
            _exiger(
                _pointeur(document, pointeur) is not None,
                f"{capacite} : le pointeur {pointeur!r} ne resout pas dans "
                f"{fichier}. Le contrat servi a change, ou le registre pointe a "
                "cote -- dans les deux cas la capacite n est plus temoignee.",
            )
            return Temoin(genre, f"{fichier}#{pointeur}", "contrat", etablit, nepas)

        composant = str(temoin.get("composant") or "")
        if genre == "cas_de_conformite":
            identifiant = str(temoin.get("id"))
            connus = self._cas.get(composant, set())
            _exiger(
                bool(connus),
                f"{capacite} : aucun index de conformite collecte pour le "
                f"composant {composant!r}",
            )
            _exiger(
                identifiant in connus,
                f"{capacite} : le cas de conformite {identifiant!r} est absent de "
                f"l index de {composant} ({len(connus)} cas collectes)",
            )
            return Temoin(genre, identifiant, composant, etablit, nepas)

        fichier = str(temoin.get("fichier"))
        nom = str(temoin.get("nom"))
        connus_tests = self._tests.get(composant, set())
        _exiger(
            bool(connus_tests),
            f"{capacite} : aucun index de tests collecte pour le composant "
            f"{composant!r} (collectes : {', '.join(sorted(self._tests)) or 'aucun'})",
        )
        _exiger(
            (fichier, nom) in connus_tests,
            f"{capacite} : le test {composant}:{fichier}::{nom} est absent de "
            f"l index ({len(connus_tests)} cas collectes). Il a ete renomme ou "
            "supprime, et la capacite n est plus surveillee par lui.",
        )
        return Temoin(genre, f"{fichier}::{nom}", composant, etablit, nepas)


def charger(racine: Path, temoins: Path | None = None) -> Registre:
    """Charger le registre, en resolvant TOUS les temoins.

    🔴 Le chargement refuse si un seul temoin ne resout pas. Il ne les ignore
    pas silencieusement : un registre qui laisserait tomber un temoin casse
    compterait la capacite comme temoignee alors qu elle ne l est plus.
    """
    cible = racine / "capacites.json"
    _exiger(cible.is_file(), f"registre absent : {cible}")
    brut = json.loads(cible.read_text(encoding="utf-8"))

    resolveur = _Resolveur(temoins or RACINE_TEMOINS)
    entrees = list(brut.get("capacites") or [])
    _exiger(bool(entrees), f"{cible.name} ne porte aucune capacite")

    identifiants: list[str] = []
    comptabilisees: list[Capacite] = []
    sans_temoin: list[Capacite] = []

    for entree in entrees:
        identifiant = str(entree.get("id") or "")
        _exiger(bool(identifiant), f"{cible.name} : une capacite sans identifiant")
        identifiants.append(identifiant)

        for champ, domaine in (
            ("domaine", DOMAINES),
            ("qualification", QUALIFICATIONS),
            ("automatisation", AUTOMATISATIONS),
        ):
            valeur = str(entree.get(champ))
            _exiger(
                valeur in domaine,
                f"{identifiant} : {champ} {valeur!r} hors du domaine ferme "
                f"({', '.join(domaine)})",
            )

        # 🔴 Les sept champs que le porteur du projet a demandes sont EXIGES.
        # Une capacite sans « ce qu elle sait faire » ou sans « ses limites »
        # serait une ligne de catalogue, pas une capacite documentee.
        for champ in (
            "sait_faire",
            "donnees_exploitees",
            "resultats",
            "preuves_produites",
        ):
            _exiger(
                bool(str(entree.get(champ) or "").strip()),
                f"{identifiant} : champ {champ!r} vide. Les sept champs du "
                "registre sont exiges -- une capacite sans eux est une ligne de "
                "catalogue, pas une capacite documentee.",
            )

        # 🔴 LA VOIE DE PRODUCTION, exigee a partir du schema 2.
        #
        # ⚠ L accord avec l absence de temoin est verifie dans les DEUX sens :
        # une capacite temoignee qui porterait `aucune` se presenterait comme
        # improductible alors qu elle est comptabilisee, et une absence qui
        # porterait une vraie voie se presenterait comme productible.
        voie = entree.get("voie_de_production")
        if int(brut.get("schema_version") or 1) >= SCHEMA_EXIGEANT_LA_VOIE:
            _exiger(
                voie in VOIES_DE_PRODUCTION,
                f"{identifiant} : voie_de_production {voie!r} hors du domaine "
                f"ferme ({', '.join(VOIES_DE_PRODUCTION)}). 🔴 A partir du "
                f"schema {SCHEMA_EXIGEANT_LA_VOIE} elle est EXIGEE : sans elle, "
                "un consommateur ne peut pas savoir ce qui doit exister pour "
                "que le temoin soit producible, et il devine.",
            )
        else:
            _exiger(
                voie is None,
                f"{identifiant} : porte une voie_de_production alors que le "
                f"schema est {brut.get('schema_version')}. Un champ servi par "
                "un schema qui ne le declare pas ne sera lu par aucun "
                "consommateur conforme.",
            )

        # 🔴 Aucun rattachement reglementaire. Ce registre est transversal.
        texte = json.dumps(entree, ensure_ascii=False)
        for marqueur in MARQUEURS_REGLEMENTAIRES:
            _exiger(
                marqueur not in texte,
                f"{identifiant} : porte le marqueur reglementaire {marqueur!r}. "
                "Ce registre est TRANSVERSAL : le rattachement exigence ↔ "
                "capacite appartient aux produits, qui le consomment.",
            )

        resolus = tuple(
            resolveur.resoudre(identifiant, temoin)
            for temoin in (entree.get("temoins") or [])
        )

        qualification = str(entree["qualification"])
        if qualification == "non_qualifie":
            _exiger(
                not resolus,
                f"{identifiant} : declaree `non_qualifie` mais porte "
                f"{len(resolus)} temoin(s). Le niveau et les temoins se "
                "contredisent.",
            )
        else:
            _exiger(
                bool(resolus),
                f"{identifiant} : declaree {qualification!r} sans aucun temoin. "
                "Un niveau de qualification sans temoin est une affirmation -- "
                "declarer `non_qualifie` est la conduite juste quand rien ne la "
                "temoigne.",
            )

        if voie is not None:
            _exiger(
                (voie == VOIE_DES_ABSENCES) == (not resolus),
                f"{identifiant} : voie {voie!r} et {len(resolus)} temoin(s). "
                f"🔴 La voie {VOIE_DES_ABSENCES!r} est celle des capacites SANS "
                "TEMOIN, et d elles seules : une capacite temoignee qui la "
                "porterait se presenterait comme improductible alors qu elle est "
                "comptabilisee, et une absence qui porterait une vraie voie se "
                "presenterait comme productible.",
            )

        # 🔴 Une capacite SANS LIMITE est suspecte. Toute capacite reelle a une
        # borne, et ne pas la nommer est la facon la plus courante de surlire.
        # ⚠ La liste peut etre vide pour une capacite etroite : le controle
        # porte sur la PRESENCE du champ, pas sur son remplissage.
        _exiger(
            "limites" in entree,
            f"{identifiant} : champ `limites` absent. Une capacite sans borne "
            "nommee est la facon la plus courante de surlire.",
        )

        capacite = Capacite(
            identifiant=identifiant,
            libelle=str(entree.get("libelle") or ""),
            domaine=str(entree["domaine"]),
            composant=str(entree.get("composant") or ""),
            sait_faire=str(entree["sait_faire"]),
            donnees_exploitees=str(entree["donnees_exploitees"]),
            resultats=str(entree["resultats"]),
            preuves_produites=str(entree["preuves_produites"]),
            qualification=qualification,
            automatisation=str(entree["automatisation"]),
            voie_de_production=str(voie) if voie is not None else None,
            dependances=tuple(str(x) for x in (entree.get("dependances") or [])),
            temoins=resolus,
            limites=tuple(str(x) for x in (entree.get("limites") or [])),
            brut=entree,
        )
        (comptabilisees if capacite.comptabilisee else sans_temoin).append(capacite)

    doublons = sorted({i for i in identifiants if identifiants.count(i) > 1})
    _exiger(
        not doublons,
        f"{cible.name} : identifiants en double -- {doublons}. Une capacite "
        "comptee deux fois gonflerait le registre.",
    )

    return Registre(
        registre_version=str(brut.get("registre_version") or ""),
        comptabilisees=tuple(comptabilisees),
        sans_temoin=tuple(sans_temoin),
        provenance=resolveur.provenance,
        schema_version=int(brut.get("schema_version") or 1),
    )
