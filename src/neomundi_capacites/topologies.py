"""La matrice des topologies et capacites, et sa porte.

## 🔴 Ce que cette matrice est, et pourquoi elle n est PAS un second registre

Le registre des capacites repond : *« que sait faire NeoMundi ? »*. Il porte
**une** capacite de domaine `integrations`, et elle est generique --
« instrumenter un agent sans affirmer ce qu on n a pas observe », temoignee par
trois tests.

🔴 **Elle ne dit rien de l hote.** Elle ne dit pas quelle topologie a ete
mesuree contre la production, laquelle est refusee par conception, et laquelle
n a jamais tourne. C est exactement le trou que cette matrice remplit, et c est
un **axe different**, pas une redite :

| | registre des capacites | cette matrice |
|---|---|---|
| axe | composant → capacite | **integration → topologie** |
| question | que sait faire NeoMundi | **ou cela a-t-il ete demontre** |
| temoin | nom de test, contrat servi, cas fige | **phase d un releve d execution reel** |
| relation | *(autorite)* | **DEPEND du registre, jamais l inverse** |

Un test interdit a une entree de topologie de porter un champ du registre : la
fusion des deux ferait de la matrice un registre parallele, et le mot
« canonique » perdrait son sens.

## 🔴 LA PORTE : une qualification E2 ne s extrapole pas

C est la seule raison d etre de ce chargeur.

> **Une topologie declaree `e2` doit citer une PHASE SOUMISE d un releve de
> qualification copie a l octet. Sinon le chargement est refuse.**

Et la reciproque, qui compte autant :

> **Une topologie `non_teste` ou `theorique` ne peut citer AUCUN releve.** Ce
> que personne n a execute ne peut pas s adosser a une execution.

⚠ Un refus **demontre** est un fait, pas une absence : une topologie
`non_supporte` au niveau `e2` doit citer une phase **non soumise** portant un
`status` nomme. « Refuse sur un appel reel » et « jamais essaye » sont deux
etats distincts, et les confondre est la faute que cette matrice existe pour
empecher.

## ⚠ Ce que cette matrice n etablit PAS

- 🔴 **Elle ne verifie aucune execution.** Elle resout une phase contre les
  octets d un releve. Que ce releve soit fidele est la responsabilite du depot
  qui l a produit, et son `dry_run` voisin montre ce que le meme harnais rend
  sans rien facturer.
- 🔴 **Un releve E2 n est pas un echantillon.** Deux ou quatre observations
  qualifient une chaine, pas un comportement de modele.
- 🔴 **`demontre` n est jamais `verifiable par un tiers`.** Les deux etats sont
  separes, et la facette `verification_autonome` est a `non_demontre` ou
  `non_teste` partout : `EVPACK-040` gele l emission du contrat RGC.
- ⚠ **Aucun rattachement reglementaire.** Comme le registre, et pour la meme
  raison : un identifiant d exigence ici trancherait la couverture avant de
  l avoir instruite. Les produits CONSOMMENT cette matrice.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from neomundi_capacites.registre import MARQUEURS_REGLEMENTAIRES

#: Racine des artefacts sources copies.
RACINE_SOURCES: Path = Path(__file__).resolve().parents[2] / "sources"

#: Racine de l index des temoins de test, partagee avec le registre.
RACINE_TEMOINS: Path = Path(__file__).resolve().parents[2] / "temoins"

#: 🔴 LA VERSION DE MATRICE EN SERVICE, declaree UNE fois.
#:
#: ⚠ Elle etait recopiee dans quatre etapes de CI. Une migration obligeait a
#: retrouver quatre endroits, et en oublier un aurait charge l ANCIENNE matrice
#: en silence -- une matrice qui parait simplement plus modeste.
VERSION_EN_SERVICE: str = "2026-12-03"


def racine_en_service() -> Path:
    """Le repertoire de la version de matrice en service."""
    return (
        Path(__file__).resolve().parents[2] / "topologies" / "neomundi" / VERSION_EN_SERVICE
    )

#: Etat d une topologie, domaine FERME.
#:
#: ⚠ `non_supporte` et `non_teste` ne sont PAS synonymes, et c est la
#: distinction la plus utile de ce fichier : le premier est une decision
#: justifiee, le second un blanc. Les confondre revient a presenter une
#: ignorance comme un choix.
ETATS: tuple[str, ...] = ("demontre", "theorique", "non_supporte", "non_teste")

#: Niveaux de preuve, repris VERBATIM de `neomundi-integrations/tools/registry.py`
#: plutot que redefinis. Deux echelles concurrentes dans une organisation
#: finissent toutes les deux fausses.
NIVEAUX_DE_PREUVE: dict[str, str] = {
    "e0": "rien de probant",
    "e1": "tests hors ligne",
    "e2": "plus une execution reelle contre la production, preuve consignee",
    "e3": "plus une reproduction independante par un tiers",
}

#: Qui produit la donnee. Domaine FERME.
ORIGINES: tuple[str, ...] = ("fournisseur", "hote", "appelant", "neomundi", "aucune")

#: Comment la donnee est arrivee. Domaine FERME.
#:
#: 🔴 `estimee_par_l_hote` existe parce que n8n, LiteLLM et les traceurs OTel
#: ecrivent tous un nombre qui RESSEMBLE a un decompte du fournisseur. Ne pas
#: nommer cet etat, c est accepter de le soumettre un jour.
PROVENANCES: tuple[str, ...] = (
    "publiee_par_le_fournisseur",
    "estimee_par_l_hote",
    "declaree_par_l_appelant",
    "derivee",
    "absente",
)

#: Disponibilite de la donnee dans la topologie. Domaine FERME.
#:
#: ⚠ `jamais` n est pas `zero`. Une absence notee zero devient une mesure.
DISPONIBILITES: tuple[str, ...] = (
    "toujours",
    "selon_la_route",
    "selon_la_configuration",
    "jamais",
)

#: Les six facettes d une preuve, et elles ne se resument PAS l une l autre.
#:
#: 🔴 C est le contrat directeur P0 : « Pour chaque preuve separer generation,
#: persistance, relecture, integrite, authenticite et verification autonome. »
#: Une relecture authentifiee n est pas une verification autonome, et les
#: confondre est la facon la plus courante de surlire un releve E2.
FACETTES_DE_PREUVE: tuple[str, ...] = (
    "generation",
    "persistance",
    "relecture",
    "integrite",
    "authenticite",
    "verification_autonome",
)

#: Etat d une facette de preuve. Domaine FERME.
ETATS_DE_PREUVE: tuple[str, ...] = (
    "demontre",
    "non_demontre",
    "non_teste",
    "sans_objet",
)

#: Role du rattachement d une topologie aux capacites du registre. Domaine
#: FERME, et il est lie a l etat.
#:
#: 🔴 Sans ce champ, une topologie refusee et une topologie demontree
#: citeraient la meme capacite de la meme facon -- et la liste des capacites
#: « couvertes par n8n » melangerait ce qui marche et ce qui est refuse.
#:
#: | role | ce que la topologie fait a la capacite | etat exige |
#: |---|---|---|
#: | `exerce` | elle l a mise en oeuvre, et un temoin le tient | `demontre` |
#: | `protege` | elle **empeche** une fausse mesure de l atteindre | `non_supporte` |
#: | `viserait` | elle la mettrait en oeuvre si elle tournait | `non_teste`, `theorique` |
ROLES_DE_RATTACHEMENT: dict[str, tuple[str, ...]] = {
    "exerce": ("demontre",),
    "protege": ("non_supporte",),
    "viserait": ("non_teste", "theorique"),
}

#: 🔴 Champs qui appartiennent au REGISTRE. Leur presence dans une topologie
#: est refusee : ce serait le debut de la fusion des deux, et la fusion ferait
#: de la matrice un registre parallele.
CHAMPS_DU_REGISTRE: tuple[str, ...] = (
    "sait_faire",
    "temoins",
    "donnees_exploitees",
    "preuves_produites",
    "automatisation",
    "qualification",
)


class MatriceRefusee(Exception):
    """La matrice est absente, incoherente, ou extrapole une qualification."""


@dataclass(frozen=True)
class PhaseResolue:
    """Une phase d un releve d execution, resolue contre ses octets."""

    fichier: str
    phase: str
    soumise: bool
    statut: str


@dataclass(frozen=True)
class Topologie:
    """Une topologie d execution, et l etat exact de ce qui y est demontre."""

    identifiant: str
    libelle: str
    integration: str
    etat: str
    niveau_de_preuve: str
    perimetre: str
    role: str
    phases: tuple[PhaseResolue, ...]
    tests: tuple[str, ...]
    capacites: tuple[str, ...]
    limites: tuple[str, ...]
    extensions: tuple[dict[str, Any], ...]
    preuves: dict[str, str]
    brut: dict[str, Any] = field(repr=False, default_factory=dict)

    @property
    def demontree_en_reel(self) -> bool:
        """🔴 La porte, en une ligne : une phase soumise, ou rien."""
        return any(p.soumise for p in self.phases)

    @property
    def refus_demontre(self) -> bool:
        """Un refus eprouve sur un appel reel -- un fait, pas une absence."""
        return self.etat == "non_supporte" and any(not p.soumise for p in self.phases)


@dataclass(frozen=True)
class Integration:
    """Les faits invariants d une integration, confrontes a son manifeste."""

    slug: str
    hote: str
    runtime: str
    hote_verifie: str
    niveau_declare: str
    brut: dict[str, Any] = field(repr=False, default_factory=dict)


@dataclass(frozen=True)
class Matrice:
    """La matrice chargee, et ses decomptes."""

    matrice_version: str
    integrations: tuple[Integration, ...]
    topologies: tuple[Topologie, ...]
    provenance: dict[str, Any]
    limites: tuple[str, ...]

    def par_integration(self, slug: str) -> tuple[Topologie, ...]:
        return tuple(t for t in self.topologies if t.integration == slug)

    def par_etat(self, etat: str) -> tuple[Topologie, ...]:
        if etat not in ETATS:
            msg = f"etat {etat!r} hors du domaine ferme ({', '.join(ETATS)})"
            raise MatriceRefusee(msg)
        return tuple(t for t in self.topologies if t.etat == etat)

    def decomptes(self) -> dict[str, Any]:
        """Les effectifs, et ils se conservent."""
        par_etat = {e: len(self.par_etat(e)) for e in ETATS}
        par_niveau: dict[str, int] = {}
        for topologie in self.topologies:
            par_niveau[topologie.niveau_de_preuve] = (
                par_niveau.get(topologie.niveau_de_preuve, 0) + 1
            )
        return {
            "integrations": len(self.integrations),
            "topologies": len(self.topologies),
            "demontrees_en_reel": sum(1 for t in self.topologies if t.demontree_en_reel),
            "refus_demontres": sum(1 for t in self.topologies if t.refus_demontre),
            "phases_resolues": sum(len(t.phases) for t in self.topologies),
            "par_etat": par_etat,
            "par_niveau_de_preuve": dict(sorted(par_niveau.items())),
            "par_integration": {
                i.slug: len(self.par_integration(i.slug)) for i in self.integrations
            },
        }


def _exiger(condition: bool, message: str) -> None:
    if not condition:
        raise MatriceRefusee(message)


class _Sources:
    """Les artefacts sources, verifies AVANT toute resolution."""

    def __init__(self, racine: Path, temoins: Path) -> None:
        fiche = racine / "PROVENANCE.json"
        _exiger(fiche.is_file(), f"provenance des sources absente : {fiche}")
        self.provenance: dict[str, Any] = json.loads(fiche.read_text(encoding="utf-8"))

        # 🔴 Les empreintes sont confrontees d abord. Resoudre avant, ce serait
        # faire confiance a des octets dont on n a pas etabli qu ils sont les
        # bons -- et une phase resolue contre de mauvais octets est pire qu une
        # phase non resolue, parce qu elle a l air tenue.
        self.preuves: dict[str, Any] = {}
        self.manifestes: dict[str, Any] = {}
        for artefact in self.provenance.get("preuves") or []:
            nom = str(artefact["fichier"])
            self.preuves[nom] = self._lire(racine, artefact)
        for artefact in self.provenance.get("manifestes") or []:
            nom = str(artefact["fichier"])
            charge = self._lire(racine, artefact)
            self.manifestes[str(charge.get("slug") or nom)] = charge

        # L index des tests, partage avec le registre. ⚠ Il suit quatre
        # conventions de nommage et il est date : un composant absent n est pas
        # un composant sans test (voir `lacune_d_index`).
        self.tests: dict[str, set[tuple[str, str]]] = {}
        for index in sorted((temoins / "index").glob("tests-*.json")):
            charge = json.loads(index.read_text(encoding="utf-8"))
            self.tests[str(charge["composant"])] = {
                (str(c["fichier"]), str(c["nom"])) for c in charge.get("cas") or []
            }

    @staticmethod
    def _lire(racine: Path, artefact: dict[str, Any]) -> Any:
        nom = str(artefact["fichier"])
        cible = racine / nom
        _exiger(cible.is_file(), f"source absente : {cible}")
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
        return json.loads(octets.decode("utf-8"))

    def phase(self, topologie: str, fichier: str, phase: str) -> PhaseResolue:
        """Resoudre une phase contre les `records` d un releve, ou refuser."""
        releve = self.preuves.get(fichier)
        _exiger(
            releve is not None,
            f"{topologie} : le temoin cite {fichier!r}, qui n est pas une preuve "
            f"collectee ({len(self.preuves)} collectees). 🔴 Une matrice qui "
            "accepterait un chemin inconnu accepterait n importe quelle prose.",
        )
        assert releve is not None  # noqa: S101 -- `_exiger` a deja refuse
        _exiger(
            not bool(releve.get("dry_run")),
            f"{topologie} : {fichier} est un `dry_run`. 🔴 Un essai a blanc ne "
            "facture rien, n ouvre aucun socket et ne temoigne d AUCUNE "
            "execution contre la production.",
        )
        enregistrements = [r for r in (releve.get("records") or []) if isinstance(r, dict)]
        _exiger(
            bool(enregistrements),
            f"{topologie} : {fichier} ne porte aucun `records`",
        )
        trouves = [r for r in enregistrements if str(r.get("phase")) == phase]
        _exiger(
            bool(trouves),
            f"{topologie} : la phase {phase!r} est ABSENTE de {fichier}. Les "
            f"phases connues sont : "
            f"{sorted({str(r.get('phase')) for r in enregistrements})}",
        )
        # ⚠ Une phase peut apparaitre PLUSIEURS fois : le releve de `langchain`
        # porte cinq enregistrements `plain_chain`. 🔴 Mais elles doivent toutes
        # s accorder sur `submitted` -- un lot ou deux enregistrements de meme
        # nom divergent ne temoigne de rien de precis, et la moyenne d un succes
        # et d un refus n existe pas.
        issues = {bool(r.get("submitted")) for r in trouves}
        _exiger(
            len(issues) == 1,
            f"{topologie} : les {len(trouves)} enregistrements de la phase "
            f"{phase!r} dans {fichier} ne s accordent PAS sur `submitted`. Un "
            "nom de phase qui couvre a la fois un succes et un refus ne "
            "temoigne de rien.",
        )
        soumise = issues.pop()
        statuts = {str(r.get("status") or "") for r in trouves}
        _exiger(
            all(statuts) and len(statuts) == 1,
            f"{topologie} : la phase {phase!r} de {fichier} porte les statuts "
            f"{sorted(statuts)}. Une phase sans statut, ou a statuts "
            "divergents, ne dit ni un succes ni un refus.",
        )
        return PhaseResolue(
            fichier=fichier, phase=phase, soumise=soumise, statut=statuts.pop()
        )

    def test(self, topologie: str, reference: dict[str, Any]) -> str:
        """Resoudre un nom de test contre l index, ou refuser."""
        composant = str(reference.get("composant") or "")
        fichier = str(reference.get("fichier") or "")
        nom = str(reference.get("nom") or "")
        connus = self.tests.get(composant, set())
        _exiger(
            bool(connus),
            f"{topologie} : aucun index de tests collecte pour le composant "
            f"{composant!r} (collectes : {', '.join(sorted(self.tests)) or 'aucun'})",
        )
        _exiger(
            (fichier, nom) in connus,
            f"{topologie} : le test {composant}:{fichier}::{nom} est absent de "
            f"l index ({len(connus)} cas collectes). Il a ete renomme, supprime, "
            "ou l index est anterieur a lui.",
        )
        return f"{composant}:{fichier}::{nom}"

    def composant_absent_de_l_index(self, composant: str, fichier_attendu: str) -> bool:
        """⚠ Le composant est-il VRAIMENT absent de l index pour ce fichier ?

        🔴 C est le controle qui garde l echappatoire `lacune_d_index` : le jour
        ou le collecteur voit enfin ces cas, l echappatoire devient fausse et la
        matrice refuse de charger. Une derogation qui ne se dissout pas toute
        seule se perd.
        """
        connus = self.tests.get(composant, set())
        return not any(fichier == fichier_attendu for fichier, _ in connus)


def _verifier_domaines_fermes(identifiant: str, entree: dict[str, Any]) -> None:
    etat = str((entree.get("etat_de_qualification") or {}).get("etat"))
    _exiger(
        etat in ETATS,
        f"{identifiant} : etat {etat!r} hors du domaine ferme ({', '.join(ETATS)})",
    )
    niveau = str((entree.get("etat_de_qualification") or {}).get("niveau_de_preuve"))
    _exiger(
        niveau in NIVEAUX_DE_PREUVE,
        f"{identifiant} : niveau_de_preuve {niveau!r} hors du domaine ferme "
        f"({', '.join(sorted(NIVEAUX_DE_PREUVE))})",
    )
    for donnee in entree.get("donnees") or []:
        for champ, domaine in (
            ("origine", ORIGINES),
            ("provenance", PROVENANCES),
            ("disponibilite", DISPONIBILITES),
        ):
            valeur = str(donnee.get(champ))
            _exiger(
                valeur in domaine,
                f"{identifiant} : donnee {donnee.get('champ')!r} porte "
                f"{champ}={valeur!r}, hors du domaine ferme ({', '.join(domaine)})",
            )
        # 🔴 Une donnee absente ne porte pas d unite, et une donnee presente en
        # porte une. Sans ce controle, une absence prend l apparence d un zero.
        if str(donnee.get("provenance")) == "absente":
            _exiger(
                str(donnee.get("disponibilite")) == "jamais",
                f"{identifiant} : donnee {donnee.get('champ')!r} de provenance "
                "`absente` mais disponible. 🔴 Une absence qui parait "
                "disponible devient un zero.",
            )

    preuves = entree.get("preuves") or {}
    for facette in FACETTES_DE_PREUVE:
        valeur = str(preuves.get(facette))
        _exiger(
            valeur in ETATS_DE_PREUVE,
            f"{identifiant} : facette de preuve {facette!r} = {valeur!r}, hors du "
            f"domaine ferme ({', '.join(ETATS_DE_PREUVE)}). 🔴 Les six facettes "
            "sont exigees : une relecture authentifiee n est pas une "
            "verification autonome.",
        )


def _verifier_la_porte(
    identifiant: str,
    etat: str,
    niveau: str,
    phases: tuple[PhaseResolue, ...],
) -> None:
    """🔴 LA PORTE. Une qualification E2 ne s extrapole pas a une topologie.

    Quatre refus, et chacun ferme une facon reelle de surlire :

    1. `e2` sans phase soumise -- l extrapolation que tout ce chantier
       existe pour empecher ;
    2. `non_teste` ou `theorique` citant un releve -- ce que personne n a
       execute ne s adosse pas a une execution ;
    3. `non_supporte` au niveau `e2` sans refus eprouve -- « refuse sur un
       appel reel » et « jamais essaye » sont deux etats distincts ;
    4. `e3` -- personne hors de l equipe n a rien reproduit, et le declarer
       serait une affirmation sans tiers.
    """
    soumises = [p for p in phases if p.soumise]
    refusees = [p for p in phases if not p.soumise]

    if niveau == "e2":
        _exiger(
            bool(soumises) or etat == "non_supporte",
            f"{identifiant} : declaree `e2` et `{etat}` sans AUCUNE phase "
            "soumise. 🔴 C est l extrapolation que cette porte existe pour "
            "refuser : E2 veut dire « une execution reelle contre la "
            "production, preuve consignee », et une topologie voisine ne "
            "l herite pas.",
        )
    if niveau in ("e0", "e1"):
        _exiger(
            not phases,
            f"{identifiant} : declaree `{niveau}` mais cite {len(phases)} "
            f"phase(s) d un releve reel. 🔴 Un releve d execution est un temoin "
            f"E2 : le citer au niveau `{niveau}` sous-declare la preuve "
            "disponible, ou cite le releve d une autre topologie.",
        )
    _exiger(
        niveau != "e3",
        f"{identifiant} : declaree `e3`. 🔴 E3 exige une reproduction par un "
        "TIERS, avec ses propres cles. Aucune integration ne l a, et un second "
        "passage par nous n en est pas un.",
    )

    if etat == "demontre":
        _exiger(
            niveau in ("e1", "e2"),
            f"{identifiant} : `demontre` au niveau {niveau!r}. Un etat demontre "
            "demande au moins des tests hors ligne.",
        )
    if etat in ("non_teste", "theorique"):
        _exiger(
            not phases and niveau == "e0",
            f"{identifiant} : `{etat}` mais porte un niveau {niveau!r} ou "
            f"{len(phases)} phase(s). 🔴 Ce que personne n a execute ne peut "
            "pas s adosser a une execution. Si une epreuve existe, l etat "
            f"n est plus `{etat}`.",
        )
    if etat == "non_supporte" and niveau == "e2":
        _exiger(
            bool(refusees) and not soumises,
            f"{identifiant} : `non_supporte` au niveau `e2` mais sans refus "
            "eprouve sur un appel reel. ⚠ « Refuse sur un appel reel » et "
            "« jamais essaye » sont deux etats distincts, et les confondre "
            "presente une ignorance comme un choix.",
        )


def charger(
    racine: Path,
    capacites_declarees: frozenset[str],
    sources: Path | None = None,
    temoins: Path | None = None,
) -> Matrice:
    """Charger la matrice, en resolvant TOUTES ses phases et tous ses tests.

    🔴 Le chargement refuse si une seule reference ne resout pas. Il ne les
    ignore pas : une matrice qui laisserait tomber une phase cassee compterait
    la topologie comme demontree alors qu elle ne l est plus -- et une matrice
    qui manque de temoins **parait simplement plus modeste**.
    """
    cible = racine / "topologies.json"
    _exiger(cible.is_file(), f"matrice absente : {cible}")
    brut = json.loads(cible.read_text(encoding="utf-8"))

    depot = _Sources(sources or RACINE_SOURCES, temoins or RACINE_TEMOINS)

    # 🔴 Aucun rattachement reglementaire, comme le registre et pour la meme
    # raison : un identifiant d exigence ici trancherait la couverture avant de
    # l avoir instruite.
    texte_entier = cible.read_text(encoding="utf-8")
    for marqueur in MARQUEURS_REGLEMENTAIRES:
        _exiger(
            marqueur not in texte_entier,
            f"la matrice porte le marqueur reglementaire {marqueur!r}. Elle est "
            "TRANSVERSALE : le rattachement exigence ↔ topologie appartient aux "
            "produits, qui la consomment.",
        )

    integrations: list[Integration] = []
    for entree in brut.get("integrations") or []:
        slug = str(entree.get("slug") or "")
        _exiger(bool(slug), "une integration sans slug")
        manifeste = depot.manifestes.get(slug)
        _exiger(
            manifeste is not None,
            f"integration {slug!r} : aucun manifeste collecte "
            f"({', '.join(sorted(depot.manifestes))})",
        )
        assert manifeste is not None  # noqa: S101 -- `_exiger` a deja refuse

        # 🔴 LE CONTROLE DE DERIVE. La version d hote declaree ici doit etre
        # CELLE DU MANIFESTE. Sans lui, la matrice vieillirait en silence : le
        # jour ou une integration qualifie une nouvelle version, la matrice
        # continuerait d annoncer l ancienne, et personne ne le saurait.
        attendue = str(
            ((manifeste.get("compatibility") or {}).get("target") or {}).get("verified")
        )
        _exiger(
            str(entree.get("hote_verifie")) == attendue,
            f"integration {slug!r} : hote_verifie={entree.get('hote_verifie')!r} "
            f"alors que le manifeste collecte declare {attendue!r}. 🔴 La matrice "
            "a derive de son manifeste, ou le manifeste a bouge sans elle.",
        )
        attendu_niveau = str((manifeste.get("evidence") or {}).get("level"))
        _exiger(
            str(entree.get("niveau_declare")) == attendu_niveau,
            f"integration {slug!r} : niveau_declare="
            f"{entree.get('niveau_declare')!r} alors que le manifeste declare "
            f"{attendu_niveau!r}",
        )
        attendu_runtime = str(manifeste.get("runtime") or "python")
        _exiger(
            str(entree.get("runtime")) == attendu_runtime,
            f"integration {slug!r} : runtime={entree.get('runtime')!r} alors que "
            f"le manifeste declare {attendu_runtime!r}",
        )
        integrations.append(
            Integration(
                slug=slug,
                hote=str(entree.get("hote") or ""),
                runtime=attendu_runtime,
                hote_verifie=attendue,
                niveau_declare=attendu_niveau,
                brut=entree,
            )
        )

    # 🔴 Aucune integration collectee ne doit rester SANS topologie. Une lacune
    # doit se voir : c est la meme regle que « la CI refuse un domaine vide »
    # du registre. Sans elle, une integration ajoutee au depot source
    # disparaitrait du raisonnement.
    declarees = {i.slug for i in integrations}
    manquantes = sorted(set(depot.manifestes) - declarees)
    _exiger(
        not manquantes,
        f"integrations collectees et absentes de la matrice : {manquantes}. 🔴 Une "
        "integration sans topologie disparait du raisonnement.",
    )

    identifiants: list[str] = []
    topologies: list[Topologie] = []
    for entree in brut.get("topologies") or []:
        identifiant = str(entree.get("id") or "")
        _exiger(bool(identifiant), "une topologie sans identifiant")
        identifiants.append(identifiant)

        slug = str(entree.get("integration") or "")
        _exiger(
            slug in declarees,
            f"{identifiant} : integration {slug!r} absente du bloc "
            f"`integrations` ({', '.join(sorted(declarees))})",
        )
        _exiger(
            identifiant.startswith(f"TOPO-{slug.upper().replace('-', '')}-")
            or identifiant.startswith(f"TOPO-{slug.upper()}-"),
            f"{identifiant} : l identifiant ne nomme pas son integration "
            f"{slug!r}. Un identifiant stable se lit sans le document.",
        )

        # 🔴 Aucun champ du registre. La fusion des deux ferait de la matrice un
        # registre parallele, et les deux divergeraient.
        intrus = sorted(set(CHAMPS_DU_REGISTRE) & set(entree))
        _exiger(
            not intrus,
            f"{identifiant} : porte des champs du REGISTRE -- {intrus}. Deux "
            "autorites distinctes : la matrice DEPEND du registre, jamais "
            "l inverse.",
        )

        for champ in ("libelle", "execution", "versions", "etat_de_qualification"):
            _exiger(
                bool(entree.get(champ)),
                f"{identifiant} : champ {champ!r} vide ou absent",
            )
        for champ in ("donnees", "limites", "extensions", "references", "mesure"):
            _exiger(
                champ in entree,
                f"{identifiant} : champ {champ!r} absent. Les neuf exigences du "
                "cadrage sont toutes obligatoires -- une topologie sans "
                "`limites` ni `extensions` est une ligne de catalogue.",
            )

        _verifier_domaines_fermes(identifiant, entree)

        qualification = entree["etat_de_qualification"]
        etat = str(qualification["etat"])
        niveau = str(qualification["niveau_de_preuve"])
        perimetre = str(qualification.get("perimetre") or "")
        _exiger(
            bool(perimetre),
            f"{identifiant} : `perimetre` vide. 🔴 Un etat sans perimetre se lit "
            "comme un etat general, et c est exactement l extrapolation.",
        )

        references = entree.get("references") or {}
        temoin = references.get("temoin")
        phases: tuple[PhaseResolue, ...] = ()
        if temoin:
            fichier = str(temoin.get("fichier") or "")
            noms = [str(p) for p in (temoin.get("phases") or [])]
            _exiger(
                bool(noms),
                f"{identifiant} : temoin {fichier!r} sans phase nommee. 🔴 Citer "
                "un fichier sans nommer la phase, c est s adosser au releve "
                "d une autre topologie.",
            )
            phases = tuple(depot.phase(identifiant, fichier, nom) for nom in noms)

        _verifier_la_porte(identifiant, etat, niveau, phases)

        tests: tuple[str, ...] = ()
        lacune = references.get("lacune_d_index")
        if lacune:
            composant = str(lacune.get("composant") or "")
            fichier_attendu = str(lacune.get("fichier_attendu") or "")
            _exiger(
                bool(str(lacune.get("raison") or "").strip()),
                f"{identifiant} : `lacune_d_index` sans raison. Une derogation "
                "sans motif ecrit se perd.",
            )
            _exiger(
                depot.composant_absent_de_l_index(composant, fichier_attendu),
                f"{identifiant} : `lacune_d_index` invoque pour "
                f"{composant}:{fichier_attendu}, mais l index LE PORTE "
                "desormais. 🟢 La lacune est comblee : cablez le temoin de test "
                "et retirez la derogation.",
            )
        else:
            tests = tuple(
                depot.test(identifiant, reference)
                for reference in (references.get("tests") or [])
            )
            if niveau in ("e1", "e2") and etat in ("demontre", "non_supporte"):
                _exiger(
                    bool(tests),
                    f"{identifiant} : `{etat}` au niveau {niveau!r} sans aucun "
                    "test resolu et sans `lacune_d_index`. ⚠ Un etat tenu par "
                    "rien de surveille regresse sans bruit.",
                )

        capacites = tuple(str(c) for c in (references.get("capacites") or []))
        _exiger(
            bool(capacites),
            f"{identifiant} : aucune capacite du registre citee. 🔴 La matrice "
            "DEPEND du registre : une topologie qui ne s y rattache pas decrit "
            "une capacite que le registre ignore.",
        )
        inconnues = sorted(set(capacites) - set(capacites_declarees))
        _exiger(
            not inconnues,
            f"{identifiant} : cite des capacites absentes du registre -- "
            f"{inconnues}. Soit une capacite renommee, soit une invention.",
        )

        # 🔴 Le ROLE du rattachement, et il doit s accorder a l etat. Sans lui,
        # la liste des capacites « couvertes par n8n » melangerait ce qui marche
        # et ce qui est refuse.
        role = str(references.get("role") or "")
        _exiger(
            role in ROLES_DE_RATTACHEMENT,
            f"{identifiant} : role de rattachement {role!r} hors du domaine "
            f"ferme ({', '.join(ROLES_DE_RATTACHEMENT)})",
        )
        _exiger(
            etat in ROLES_DE_RATTACHEMENT[role],
            f"{identifiant} : role {role!r} avec l etat {etat!r}. Un role "
            f"{role!r} exige un etat parmi "
            f"{', '.join(ROLES_DE_RATTACHEMENT[role])} -- sinon la matrice "
            "annonce comme exercee une capacite qu une topologie refuse.",
        )

        preuves = {f: str((entree.get("preuves") or {})[f]) for f in FACETTES_DE_PREUVE}

        # 🔴 `EVPACK-040`. Une verification autonome demontree exigerait un
        # relevé de contrat RGC a verdict positif. Aucun n existe : la porte est
        # armee, pas exercee, et une etape de CI verifie qu aucune topologie ne
        # la declare.
        if preuves["verification_autonome"] == "demontre":
            releve_rgc = references.get("verification_rgc")
            _exiger(
                bool(releve_rgc),
                f"{identifiant} : declare une verification autonome DEMONTREE "
                "sans relever de contrat RGC. 🔴 `EVPACK-040` gele l emission "
                "du contrat : une observation relue avec une cle n est pas "
                "verifiable par un tiers sans cle.",
            )
            # 🔴 ET le relevé doit TENIR. Jusqu ici la porte ne verifiait que la
            # PRESENCE du champ : un chemin fantaisiste, ou un relevé dont les
            # criteres echouent, l aurait franchie. Un champ present ne tient
            # rien -- c est la meme faute qu une facette sans temoin, un cran
            # plus bas.
            #
            # ⚠ `depot.phase` confronte chaque critere aux `records` de la copie
            # a l octet, exactement comme pour une phase d execution. Aucun
            # second mecanisme : le meme.
            assert releve_rgc is not None  # noqa: S101 -- `_exiger` a deja refuse
            fichier_rgc = str(releve_rgc.get("fichier") or "")
            criteres = [str(p) for p in (releve_rgc.get("criteres") or [])]
            _exiger(
                bool(criteres),
                f"{identifiant} : `verification_rgc` cite {fichier_rgc!r} sans "
                "nommer de critere. 🔴 Citer un relevé sans nommer ce qu on y "
                "lit, c est s adosser a son titre.",
            )
            echoues = [
                p.phase
                for p in (
                    depot.phase(identifiant, fichier_rgc, nom) for nom in criteres
                )
                if not p.soumise
            ]
            _exiger(
                not echoues,
                f"{identifiant} : {len(echoues)} critere(s) de verification "
                f"autonome ne sont PAS satisfaits dans {fichier_rgc} -- "
                f"{echoues}. Un verdict porte malgre un critere en echec serait "
                "une qualification de complaisance.",
            )
        # Une persistance demontree demande une relecture, et pas l inverse :
        # une relecture EST la facon dont on etablit la persistance.
        if preuves["persistance"] == "demontre":
            _exiger(
                preuves["relecture"] == "demontre",
                f"{identifiant} : persistance `demontre` et relecture "
                f"{preuves['relecture']!r}. 🔴 Un accuse de reception n est pas "
                "une persistance : seule la relecture l etablit.",
            )

        topologies.append(
            Topologie(
                identifiant=identifiant,
                libelle=str(entree["libelle"]),
                integration=slug,
                etat=etat,
                niveau_de_preuve=niveau,
                perimetre=perimetre,
                role=role,
                phases=phases,
                tests=tests,
                capacites=capacites,
                limites=tuple(str(x) for x in (entree.get("limites") or [])),
                extensions=tuple(entree.get("extensions") or []),
                preuves=preuves,
                brut=entree,
            )
        )

    _exiger(bool(topologies), f"{cible.name} ne porte aucune topologie")
    doublons = sorted({i for i in identifiants if identifiants.count(i) > 1})
    _exiger(
        not doublons,
        f"{cible.name} : identifiants en double -- {doublons}. Une topologie "
        "comptee deux fois gonflerait la matrice.",
    )

    # ⚠ Chaque integration doit porter au moins une topologie, et une
    # integration qualifiee E2 au manifeste doit en porter au moins une
    # DEMONTREE EN REEL -- sinon le manifeste et la matrice se contredisent.
    for integration in integrations:
        siennes = [t for t in topologies if t.integration == integration.slug]
        _exiger(
            bool(siennes),
            f"integration {integration.slug!r} : aucune topologie. Une lacune "
            "doit se voir.",
        )
        if integration.niveau_declare == "e2":
            _exiger(
                any(t.demontree_en_reel for t in siennes),
                f"integration {integration.slug!r} : le manifeste declare `e2` et "
                "AUCUNE de ses topologies ne cite une phase soumise. 🔴 Le "
                "manifeste et la matrice se contredisent : l un des deux a tort.",
            )

    return Matrice(
        matrice_version=str(brut.get("matrice_version") or ""),
        integrations=tuple(integrations),
        topologies=tuple(topologies),
        provenance=depot.provenance,
        limites=tuple(str(x) for x in (brut.get("limites") or [])),
    )
