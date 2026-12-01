"""Le Technology Asset Catalog — DISTINCT du registre, et relie par ses ids.

## 🔴 Deux artefacts, deux autorites, et une dependance qui va dans UN sens

| | registre des capacites | catalogue des actifs |
|---|---|---|
| ce qu il recense | ce que NeoMundi **sait faire** | ce que NeoMundi **possede** |
| l unite | une capacite, `CAP-…` | un actif, `ASSET-…` |
| ce qui l autorise | un **temoin** resolvable | une **existence** verifiable |
| ce qu il porte en plus | rien | proprietaire, **droits**, couts |
| sa question | « est-ce vrai ? » | « a qui est-ce, et a quelles conditions ? » |

🔴 **Le catalogue DEPEND du registre, jamais l inverse.** Un actif cite les
capacites qu il porte ; une capacite ne connait aucun actif. C est ce sens-la
qui justifie la co-localisation : un consommateur du catalogue a besoin du
registre de toute facon.

⚠ **L erreur symetrique a deja ete payee dans ce chantier** : le registre avait
d abord vecu DANS le moteur de couverture, et un futur produit ISO aurait du
installer le moteur EU AI Act pour lire des capacites. La dependance etait
inversee. Ici elle ne l est pas.

## 🔴 Le lien est VERIFIE, pas declare

Tout `CAP-…` cite par un actif doit exister dans le registre charge. Un
catalogue dont les liens ne sont pas controles pourrit en silence : une capacite
renommee laisse un actif pointant vers rien, et personne ne le sait.

⚠ Et le controle va **plus loin** : une capacite **comptabilisee** doit etre
portee par **au moins un** actif. Une capacite que personne ne possede est soit
une capacite fantome, soit un actif manquant au catalogue -- dans les deux cas,
quelque chose a dire.

## 🔴 Ce que ce catalogue N INVENTE PAS

**Proprietaire, droits et couts sont des faits juridiques et organisationnels.**
Ils ne se deduisent d aucun fichier. Ils sont donc `null` et comptes comme
**absents declares** -- jamais combles par une valeur plausible.

⚠ Un catalogue d actifs dont les droits seraient devines serait plus dangereux
qu un catalogue absent : on s en servirait pour decider d une cession ou d une
licence.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

#: 🔴 Domaine FERME de la nature d un actif.
#:
#: ⚠ `corpus` et `jeu_de_donnees` sont separes a dessein : un corpus est un
#: materiau d epreuve, un jeu de donnees est une ressource amont sous licence.
#: Les confondre fait oublier la licence.
NATURES: tuple[str, ...] = (
    "service",
    "moteur",
    "contrat",
    "bibliotheque",
    "interface",
    "corpus",
    "jeu_de_donnees",
    "registre",
    "outil",
)

#: Domaine FERME de la visibilite du depot qui porte l actif.
VISIBILITES: tuple[str, ...] = ("prive", "public", "sans_depot")

#: 🔴 Domaine FERME de l etat de service.
#:
#: `en_service` ne dit PAS « deploye » : il dit qu un consommateur s en sert.
#: La seule autorite sur ce qui tourne reste l etiquette de l image.
ETATS_DE_SERVICE: tuple[str, ...] = (
    "en_service",
    "en_construction",
    "gele",
    "archive",
)

#: Les trois champs que ce catalogue ne remplit JAMAIS lui-meme.
#:
#: Ils sont la raison d etre du catalogue -- et precisement ce que le registre
#: des capacites ne pouvait pas porter.
CHAMPS_NON_TECHNIQUES: tuple[str, ...] = (
    "proprietaire",
    "droits",
    "cout_annuel_eur",
)


class CatalogueRefuse(Exception):
    """Le catalogue, ou son lien au registre, ne se tient pas."""


def _exiger(condition: bool, message: str) -> None:
    if not condition:
        raise CatalogueRefuse(message)


@dataclass(frozen=True)
class Actif:
    """Un actif technologique, et les capacites qu il porte."""

    identifiant: str
    nom: str
    nature: str
    depot: str | None
    visibilite: str
    etat: str
    ce_que_c_est: str
    capacites: tuple[str, ...]
    #: 🔴 `None` = ABSENT DECLARE, jamais « aucun ».
    proprietaire: str | None
    droits: str | None
    cout_annuel_eur: float | None
    limites: tuple[str, ...]
    #: Pour un actif qui ne porte AUCUNE capacite -- un corpus, un jeu de
    #: donnees. ⚠ Obligatoire dans ce cas : un actif sans capacite et sans
    #: raison se lit comme un oubli.
    pourquoi_aucune_capacite: str | None = None

    @property
    def non_technique_renseigne(self) -> tuple[str, ...]:
        """Lesquels des trois champs non techniques sont renseignes."""
        valeurs = {
            "proprietaire": self.proprietaire,
            "droits": self.droits,
            "cout_annuel_eur": self.cout_annuel_eur,
        }
        return tuple(k for k, v in valeurs.items() if v is not None)


@dataclass(frozen=True)
class Catalogue:
    """Le catalogue charge, et ce qu il ne sait pas."""

    version: str
    actifs: tuple[Actif, ...]

    def actif(self, identifiant: str) -> Actif:
        for entree in self.actifs:
            if entree.identifiant == identifiant:
                return entree
        msg = f"actif {identifiant!r} absent du catalogue"
        raise CatalogueRefuse(msg)

    def decomptes(self) -> dict[str, Any]:
        par_nature: dict[str, int] = dict.fromkeys(NATURES, 0)
        par_etat: dict[str, int] = dict.fromkeys(ETATS_DE_SERVICE, 0)
        for entree in self.actifs:
            par_nature[entree.nature] += 1
            par_etat[entree.etat] += 1
        return {
            "version": self.version,
            "actifs": len(self.actifs),
            "par_nature": {k: v for k, v in par_nature.items() if v},
            "par_etat": {k: v for k, v in par_etat.items() if v},
            "capacites_portees": len(
                {c for a in self.actifs for c in a.capacites}
            ),
            # 🔴 Le decompte qui compte vraiment : ce que le catalogue ne sait
            # PAS. Un catalogue qui ne compte pas ses absences se lit comme
            # complet.
            "absences_declarees": {
                champ: sum(
                    1
                    for a in self.actifs
                    if champ not in a.non_technique_renseigne
                )
                for champ in CHAMPS_NON_TECHNIQUES
            },
        }

    def actifs_portant(self, capacite: str) -> tuple[str, ...]:
        return tuple(
            a.identifiant for a in self.actifs if capacite in a.capacites
        )


def charger(racine: Path, capacites_connues: frozenset[str]) -> Catalogue:
    """Charger le catalogue et VERIFIER son lien au registre.

    `capacites_connues` vient du registre -- le catalogue ne le relit pas
    lui-meme, pour qu une seule lecture du registre fasse autorite.
    """
    cible = racine / "catalogue.json"
    _exiger(cible.is_file(), f"catalogue absent : {cible}")
    brut = json.loads(cible.read_text(encoding="utf-8"))
    schema = int(brut.get("schema_version") or 0)
    _exiger(schema == 1, f"{cible.name} : schema_version {schema!r} inconnu")
    _exiger(
        bool(capacites_connues),
        "le registre charge ne porte aucune capacite : le lien ne pourrait "
        "pas etre verifie, et un lien non verifie pourrit en silence.",
    )

    actifs: list[Actif] = []
    vus: list[str] = []
    for entree in brut.get("actifs") or []:
        identifiant = str(entree["id"])
        vus.append(identifiant)
        _exiger(
            identifiant.startswith("ASSET-"),
            f"{cible.name} : {identifiant!r} ne commence pas par `ASSET-`. 🔴 Le "
            "prefixe est ce qui rend un identifiant d actif inconfondable avec "
            "un `CAP-` du registre.",
        )
        nature = str(entree["nature"])
        _exiger(
            nature in NATURES,
            f"{identifiant} : nature {nature!r} hors du domaine ferme "
            f"({', '.join(NATURES)})",
        )
        visibilite = str(entree["visibilite"])
        _exiger(
            visibilite in VISIBILITES,
            f"{identifiant} : visibilite {visibilite!r} hors du domaine ferme "
            f"({', '.join(VISIBILITES)})",
        )
        etat = str(entree["etat"])
        _exiger(
            etat in ETATS_DE_SERVICE,
            f"{identifiant} : etat {etat!r} hors du domaine ferme "
            f"({', '.join(ETATS_DE_SERVICE)})",
        )

        portees = tuple(str(x) for x in (entree.get("capacites") or []))
        # 🔴 LE LIEN, verifie. Un `CAP-` qui n existe plus laisse un actif
        # pointant vers rien, et personne ne le sait.
        for capacite in portees:
            _exiger(
                capacite.startswith("CAP-"),
                f"{identifiant} : {capacite!r} ne commence pas par `CAP-`",
            )
            _exiger(
                capacite in capacites_connues,
                f"{identifiant} : cite la capacite {capacite!r}, INCONNUE du "
                "registre. 🔴 Un lien non verifie pourrit en silence : une "
                "capacite renommee laisse un actif pointant vers rien.",
            )
        doublons = sorted({c for c in portees if portees.count(c) > 1})
        _exiger(
            not doublons,
            f"{identifiant} : capacites citees deux fois -- {doublons}",
        )

        raison = entree.get("pourquoi_aucune_capacite")
        _exiger(
            bool(portees) or bool(raison),
            f"{identifiant} : aucun `CAP-` cite et aucune raison donnee. ⚠ Un "
            "actif sans capacite et sans raison se lit comme un oubli -- un "
            "corpus n en porte aucune, et c est normal : il faut le DIRE.",
        )
        _exiger(
            not (portees and raison),
            f"{identifiant} : cite des capacites ET declare n en porter "
            "aucune. L une des deux affirmations est fausse.",
        )

        cout = entree.get("cout_annuel_eur")
        _exiger(
            cout is None or isinstance(cout, (int, float)),
            f"{identifiant} : `cout_annuel_eur` doit etre un nombre ou `null`. "
            "🔴 `null` veut dire ABSENT DECLARE -- jamais zero : un cout nul "
            "est une affirmation, une absence n en est pas une.",
        )

        actifs.append(
            Actif(
                identifiant=identifiant,
                nom=str(entree["nom"]),
                nature=nature,
                depot=(str(entree["depot"]) if entree.get("depot") else None),
                visibilite=visibilite,
                etat=etat,
                ce_que_c_est=str(entree.get("ce_que_c_est") or ""),
                capacites=portees,
                proprietaire=(
                    str(entree["proprietaire"])
                    if entree.get("proprietaire")
                    else None
                ),
                droits=(str(entree["droits"]) if entree.get("droits") else None),
                cout_annuel_eur=(float(cout) if cout is not None else None),
                limites=tuple(str(x) for x in (entree.get("limites") or [])),
                pourquoi_aucune_capacite=(str(raison) if raison else None),
            )
        )

    _exiger(bool(actifs), f"{cible.name} ne porte aucun actif")
    doublons = sorted({x for x in vus if vus.count(x) > 1})
    _exiger(not doublons, f"{cible.name} : actifs en double -- {doublons}")

    # ⚠ Un depot cite deux fois par deux actifs est souvent juste -- un depot
    # peut porter un moteur et un contrat. Mais un NOM en double est un
    # doublon deguise.
    noms = [a.nom for a in actifs]
    noms_doubles = sorted({n for n in noms if noms.count(n) > 1})
    _exiger(
        not noms_doubles,
        f"{cible.name} : noms d actifs en double -- {noms_doubles}",
    )

    return Catalogue(
        version=str(brut.get("catalogue_version") or ""), actifs=tuple(actifs)
    )


def capacites_sans_actif(
    catalogue: Catalogue, comptabilisees: frozenset[str]
) -> tuple[str, ...]:
    """Les capacites COMPTABILISEES que personne ne declare posseder.

    🔴 C est le controle qui empeche le catalogue de rester a moitie rempli
    sans que cela se voie. Une capacite comptabilisee -- donc adossee a un
    temoin resolvable -- que nul actif ne porte est soit une capacite fantome,
    soit un actif manquant. Dans les deux cas, il y a quelque chose a dire.
    """
    portees = {c for a in catalogue.actifs for c in a.capacites}
    return tuple(sorted(comptabilisees - portees))
