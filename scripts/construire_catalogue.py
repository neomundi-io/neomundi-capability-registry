"""Construire le Technology Asset Catalog, en DERIVANT son lien au registre.

🔴 Les liens actif → capacite ne sont pas ecrits a la main : ils sont **derives**
du champ `composant` de chaque capacite du registre. Un lien ecrit a la main
serait une seconde source de verite, et les deux divergeraient.

⚠ La correspondance composant → actif, elle, est declaree ici : c est le seul
jugement de ce script, et il est visible.

🔴 Toute capacite dont le composant ne tombe dans AUCUN actif est **signalee**,
et le script **refuse** d ecrire. Une capacite orpheline silencieusement rangee
dans un actif fourre-tout serait pire qu une erreur : elle serait invisible.

Operation HUMAINE. Emploi :
    python scripts/construire_catalogue.py [--verifier]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]

RACINE = Path(__file__).resolve().parents[1]

# 🔴 La version en service est declaree UNE fois, dans le paquet. La recopier
# ici obligerait a retrouver deux endroits a chaque migration, et en oublier un
# aurait construit le catalogue depuis l ANCIEN registre -- en silence.
from neomundi_capacites.registre import VERSION_EN_SERVICE  # noqa: E402

REGISTRE = RACINE / "registre" / "neomundi" / VERSION_EN_SERVICE / "capacites.json"
SORTIE = RACINE / "catalogue" / "neomundi" / VERSION_EN_SERVICE / "catalogue.json"

#: 🔴 LE seul jugement de ce script : quel composant appartient a quel actif.
#:
#: Les clefs sont les valeurs exactes du champ `composant` du registre. ⚠ Elles
#: sont comparees a l IDENTIQUE, jamais par sous-chaine : « export » et
#: « route d export » sont deux composants differents, et une comparaison par
#: sous-chaine les confondrait.
COMPOSANT_VERS_ACTIF: dict[str, str] = {
    # --- l API de mesure et ses moteurs internes
    "govern-v3": "ASSET-API-MESURE",
    "measurement_coverage": "ASSET-API-MESURE",
    "compteurs publies": "ASSET-API-MESURE",
    "esi_engine": "ASSET-API-MESURE",
    "geometry_projection": "ASSET-API-MESURE",
    "density": "ASSET-API-MESURE",
    "observation_digest": "ASSET-API-MESURE",
    "audit block": "ASSET-API-MESURE",
    "route d export": "ASSET-API-MESURE",
    "export": "ASSET-API-MESURE",
    "rejeu SSE vers REST": "ASSET-API-MESURE",
    "auth/tiers": "ASSET-API-MESURE",
    "porte d egress": "ASSET-API-MESURE",
    "garde de lignee": "ASSET-API-MESURE",
    "external_providers": "ASSET-API-MESURE",
    "business/cost_engine": "ASSET-API-MESURE",
    "portail": "ASSET-PORTAIL",
    "portail (suppressions)": "ASSET-PORTAIL",
    # --- les evaluateurs
    "evaluateurs": "ASSET-EVALUATEURS",
    "hallucination_detector": "ASSET-EVALUATEURS",
    "embedding_detector": "ASSET-EVALUATEURS",
    "evaluator_probe": "ASSET-EVALUATEURS",
    "cohere_judge": "ASSET-EVALUATEURS",
    # --- Evidence
    "protocole Evidence": "ASSET-EVIDENCE-PROTOCOLE",
    "contrat RGC": "ASSET-CONTRAT-RGC",
    "verificateur Evidence": "ASSET-EVIDENCE-VERIFICATEUR",
    "verificateur Rust et Python": "ASSET-EVIDENCE-VERIFICATEUR",
    "verificateur Rust": "ASSET-EVIDENCE-VERIFICATEUR",
    "neomundi-evidence-gateway": "ASSET-EVIDENCE-VERIFICATEUR",
    "neomundi-evidence-dossiers": "ASSET-EVIDENCE-DOSSIERS",
    # --- Station
    "neomundi-station": "ASSET-STATION",
    "gels": "ASSET-STATION",
    "bench": "ASSET-STATION",
    "neomundi-protocol-runner": "ASSET-PROTOCOL-RUNNER",
    # --- surfaces et integrations
    "Frontend_plateforme_v2": "ASSET-CONTROL-TOWER",
    "neomundi-measurement-mcp": "ASSET-MCP",
    "langchain-neomundi": "ASSET-INTEGRATIONS",
    "neomundi-integrations : otel-neomundi": "ASSET-INTEGRATIONS",
    "adk": "ASSET-INTEGRATIONS",
    "crewai": "ASSET-INTEGRATIONS",
    "agent-framework": "ASSET-INTEGRATIONS",
}

#: Les composants qui ne designent AUCUN actif, et pourquoi.
#:
#: 🔴 `aucun` est la valeur que le registre emploie pour une capacite DECLAREE
#: et non comptabilisee -- une absence. Elle ne doit etre portee par aucun
#: actif : un actif qui porterait une absence la rendrait presentable.
COMPOSANTS_SANS_ACTIF: dict[str, str] = {
    "aucun": (
        "le registre emploie `aucun` pour une capacite declaree SANS temoin, "
        "donc non comptabilisee. Un actif qui la porterait rendrait une "
        "absence presentable."
    ),
}

#: Les actifs, dans l ordre ou ils seront ecrits.
#:
#: 🔴 `proprietaire`, `droits` et `cout_annuel_eur` sont tous a `null` : ce sont
#: des faits juridiques et organisationnels, et ce script n en connait aucun.
#: Les deviner serait pire qu un catalogue absent -- on s en servirait pour
#: decider d une cession ou d une licence.
ACTIFS: tuple[dict[str, object], ...] = (
    {
        "id": "ASSET-API-MESURE",
        "nom": "API de mesure NeoMundi",
        "nature": "service",
        "depot": "neomundi-io/Backend_plateforme_v2",
        "visibilite": "prive",
        "etat": "en_service",
        "ce_que_c_est": (
            "L API qui mesure un comportement d IA en execution et publie ses "
            "signaux selon le contrat RGC, en REST et en SSE."
        ),
        "limites": [
            "🔴 La seule autorite sur ce qui tourne est l etiquette "
            "`org.opencontainers.image.revision` du conteneur en service, "
            "jamais un document.",
            "⚠ Gel operationnel en vigueur : aucune modification de cette API "
            "sans autorisation explicite.",
        ],
    },
    {
        "id": "ASSET-PORTAIL",
        "nom": "Portail client",
        "nature": "service",
        "depot": "neomundi-io/Backend_plateforme_v2",
        "visibilite": "prive",
        "etat": "en_service",
        "ce_que_c_est": (
            "La surface d inscription, de tarification, de credits et de "
            "suppression de compte."
        ),
        "limites": [
            "⚠ Porte par le meme depot que l API de mesure : deux actifs, un "
            "depot. Le catalogue le dit plutot que de les fondre."
        ],
    },
    {
        "id": "ASSET-EVALUATEURS",
        "nom": "Evaluateurs de mesure",
        "nature": "moteur",
        "depot": "neomundi-io/Backend_plateforme_v2",
        "visibilite": "prive",
        "etat": "en_service",
        "ce_que_c_est": (
            "Les juges et detecteurs qui produisent les signaux : factualite, "
            "coherence par plongements, moderation."
        ),
        "limites": [
            "🔴 Cinq signaux publies pour trois evaluateurs : deux signaux "
            "sortent du MEME appel, donc ne sont pas independants par "
            "construction.",
            "🔴 L existence d un score n etablit pas sa validite : aucun des "
            "cinq n a ete valide contre une verite de terrain.",
        ],
    },
    {
        "id": "ASSET-CONTRAT-RGC",
        "nom": "Contrat RGC de mesure",
        "nature": "contrat",
        "depot": "neomundi-io/neomundi-measurement-interoperability",
        "visibilite": "public",
        "etat": "en_service",
        "ce_que_c_est": (
            "Le contrat JSON versionne et signe de l interface de mesure : "
            "schemas, exemples et verification independante."
        ),
        "limites": [
            "🟢 C est l actif qui rend une mesure CONTESTABLE par un tiers : "
            "sans contrat servi, un signal n est qu une affirmation."
        ],
    },
    {
        "id": "ASSET-EVIDENCE-PROTOCOLE",
        "nom": "Protocole Evidence",
        "nature": "contrat",
        "depot": "neomundi-io/neomundi-evidence",
        "visibilite": "prive",
        "etat": "en_service",
        "ce_que_c_est": (
            "La specification de l archive de preuve : charge canonique, "
            "empreintes, chainage et signature detachee."
        ),
        "limites": [
            "⚠ Le protocole etablit l integrite d un enregistrement, jamais la "
            "verite d une reponse d IA."
        ],
    },
    {
        "id": "ASSET-EVIDENCE-VERIFICATEUR",
        "nom": "Verificateur Evidence",
        "nature": "outil",
        "depot": "neomundi-io/neomundi-evidence-gateway",
        "visibilite": "public",
        "etat": "en_service",
        "ce_que_c_est": (
            "Le verificateur independant d archives de preuve, en Rust et en "
            "Python, avec son corpus de conformite."
        ),
        "limites": [
            "🔴 `EVPACK-023` a montre qu une version PUBLIEE pouvait refuser "
            "des archives saines : un verificateur distribue est un actif a "
            "risque propre.",
            "⚠ La roue publiee n est pas reproductible a l octet.",
        ],
    },
    {
        "id": "ASSET-EVIDENCE-DOSSIERS",
        "nom": "Moteur de dossiers de preuve",
        "nature": "moteur",
        "depot": "neomundi-io/neomundi-evidence-dossiers",
        "visibilite": "prive",
        "etat": "en_service",
        "ce_que_c_est": (
            "L assemblage de dossiers de preuve, ses correspondances "
            "reglementaires versionnees et sa restitution. Couche 3."
        ),
        "limites": [
            "🔴 Son domaine de contribution porte CINQ niveaux et aucun ne "
            "signifie « conforme ».",
        ],
    },
    {
        "id": "ASSET-STATION",
        "nom": "Station d observation",
        "nature": "service",
        "depot": "neomundi-io/neomundi-station",
        "visibilite": "prive",
        "etat": "en_service",
        "ce_que_c_est": (
            "Les campagnes d observation reproductibles, leur registre en "
            "ajout seul chaine par empreintes, et leurs gels."
        ),
        "limites": [
            "⚠ Un verdict de reconciliation ne peut pas servir de condition de "
            "publication tant que `STATION-M05-C5` n est pas deploye."
        ],
    },
    {
        "id": "ASSET-PROTOCOL-RUNNER",
        "nom": "Protocol Runner",
        "nature": "outil",
        "depot": "neomundi-io/protocol-runner",
        "visibilite": "prive",
        "etat": "en_service",
        "ce_que_c_est": "L executeur de protocoles d observation.",
        "limites": [],
    },
    {
        "id": "ASSET-CONTROL-TOWER",
        "nom": "Control Tower",
        "nature": "interface",
        "depot": "neomundi-io/Frontend_plateforme_v2",
        "visibilite": "prive",
        "etat": "en_service",
        "ce_que_c_est": (
            "L interface operateur : console de mesure, consommation, "
            "rapports, export de preuve."
        ),
        "limites": [
            "🔴 Sa suite de tests est rouge, et `node_modules` est suivi par "
            "git : deux dettes mesurees."
        ],
    },
    {
        "id": "ASSET-SDK-PYTHON",
        "nom": "SDK Python",
        "nature": "bibliotheque",
        "depot": "neomundi-io/neomundi-python-sdk",
        "visibilite": "public",
        "etat": "en_service",
        "ce_que_c_est": "Le SDK officiel d instrumentation, publie sur PyPI.",
        "pourquoi_aucune_capacite": (
            "🔴 CONSTAT, pas un oubli. La seule capacite du domaine `sdk` du "
            "registre -- `CAP-SDK-MESURER-SANS-JAMAIS-LEVER` -- a pour temoin "
            "le depot `langchain-neomundi`, qui est ARCHIVE en lecture seule. "
            "Le SDK Python publie sur PyPI ne porte donc AUCUNE capacite "
            "adossee a un temoin propre. ⚠ C est un trou a combler : un actif "
            "public, installe par `pip`, sans temoin a son nom."
        ),
        "limites": [
            "🔴 Toute publication PyPI attend un relecteur humain -- aucune "
            "publication automatique.",
            "🔴 Aucun temoin propre au registre : son temoin vit dans un depot "
            "archive. Le catalogue le dit plutot que de ranger la capacite "
            "sous l actif des integrations, ce qui l aurait masque.",
        ],
    },
    {
        "id": "ASSET-MCP",
        "nom": "Serveur MCP de mesure",
        "nature": "interface",
        "depot": "neomundi-io/neomundi-measurement-mcp",
        "visibilite": "public",
        "etat": "en_service",
        "ce_que_c_est": (
            "L acces a la mesure depuis un agent ou un assistant, avec "
            "validation du contrat de reponse."
        ),
        "limites": [],
    },
    {
        "id": "ASSET-INTEGRATIONS",
        "nom": "Bibliotheque d integrations",
        "nature": "bibliotheque",
        "depot": "neomundi-io/neomundi-integrations",
        "visibilite": "public",
        "etat": "en_service",
        "ce_que_c_est": (
            "Les connecteurs vers les piles existantes -- LangChain, LiteLLM, "
            "OpenTelemetry, ADK, CrewAI, Agent Framework -- chacun avec son "
            "niveau de preuve calcule."
        ),
        "limites": [
            "🟢 Ce depot n a DELIBEREMENT aucun registre central a editer : un "
            "fichier partage que chaque PR touche est une machine a conflits."
        ],
    },
    {
        "id": "ASSET-REGISTRE-CAPACITES",
        "nom": "Registre canonique des capacites",
        "nature": "registre",
        "depot": "neomundi-io/neomundi-capability-registry",
        "visibilite": "prive",
        "etat": "en_service",
        "ce_que_c_est": (
            "Le registre versionne des capacites techniques, transversal et "
            "sans dependance d execution. Aucune capacite comptabilisee sans "
            "temoin resolvable."
        ),
        "pourquoi_aucune_capacite": (
            "🔴 Le registre ne se recense pas lui-meme. Une capacite "
            "`CAP-REGISTRE-…` serait circulaire : le temoin de l existence du "
            "registre serait le registre."
        ),
        "limites": [
            "⚠ Il porte 41 capacites declarees dont 4 SANS temoin, donc non "
            "comptabilisees. L ecart est l information, pas un defaut."
        ],
    },
    {
        "id": "ASSET-MOTEUR-COUVERTURE",
        "nom": "Moteur de couverture et d impact economique",
        "nature": "moteur",
        "depot": "neomundi-io/neomundi-evidence-coverage",
        "visibilite": "prive",
        "etat": "en_construction",
        "ce_que_c_est": (
            "Couche 4 : applicabilite reglementaire, agregation de couverture, "
            "taches documentaires et modele economique. Ne mesure rien, ne "
            "verifie rien, n assemble aucun dossier."
        ),
        "pourquoi_aucune_capacite": (
            "Aucune capacite du registre ne lui est encore adossee : il "
            "CONSOMME le registre et n ajoute aucune capacite de mesure. ⚠ Le "
            "jour ou il en portera une, elle devra d abord entrer au registre "
            "avec son temoin."
        ),
        "limites": [
            "🔴 Aucune de ses durees economiques n est mesuree : 21 durees a "
            "l etat `hypothese`.",
            "🔴 Aucune correspondance reglementaire n y est juridiquement "
            "validee.",
        ],
    },
    {
        "id": "ASSET-CORPUS-EU-AI-ACT",
        "nom": "Corpus EU AI Act collationne sur le JO",
        "nature": "corpus",
        "depot": "neomundi-io/neomundi-evidence-coverage",
        "visibilite": "prive",
        "etat": "en_service",
        "ce_que_c_est": (
            "Les octets officiels du reglement et de son modificatif, "
            "collationnes par le canal Cellar de l Office des publications, "
            "empreintes verifiees avant toute interpretation. 119 articles, "
            "14 annexes."
        ),
        "pourquoi_aucune_capacite": (
            "Un corpus est un MATERIAU, pas un savoir-faire. Il ne porte "
            "aucune capacite -- ce sont les moteurs qui en portent."
        ),
        "limites": [
            "🟢 Reproductible : un generateur le reconstruit a l identique et "
            "une etape CI le verifie.",
            "⚠ Les textes d article employes pour l INTERPRETATION viennent "
            "d un miroir non officiel ; seul le corpus fait foi.",
        ],
    },
    {
        "id": "ASSET-CORPUS-MED",
        "nom": "Corpus MED -- 16 reponses classees incorrectes",
        "nature": "jeu_de_donnees",
        "depot": None,
        "visibilite": "sans_depot",
        "etat": "gele",
        "ce_que_c_est": (
            "Seize reponses d IA classees incorrectes par l evaluation de "
            "reference MedMCQA, reconstituees et soumises aux verificateurs. "
            "84 fichiers, 6 fournisseurs."
        ),
        "pourquoi_aucune_capacite": (
            "Un jeu de donnees est un MATERIAU d epreuve. Il sert de terrain "
            "au protocole C06 et ne porte aucune capacite."
        ),
        "limites": [
            "🔴 LICENCE RESTRICTIVE : le jeu de donnees amont interdit la "
            "publication du texte des questions, des choix et des etiquettes "
            "de reference. Ni publication, ni redistribution.",
            "🔴 Son propre verificateur rend le code 1 : son manifeste couvre "
            "73 fichiers et 9 fichiers du sous-dossier de diagnostic ne sont "
            "pas inventories. Aucun fichier manquant, aucune empreinte "
            "divergente -- un inventaire incomplet.",
            "⚠ Il n etablit ni la justesse medicale des reponses, ni l origine "
            "ou l heure des observations.",
        ],
    },
)


def main() -> int:
    analyseur = argparse.ArgumentParser(description=__doc__)
    analyseur.add_argument("--verifier", action="store_true")
    arguments = analyseur.parse_args()

    registre = json.loads(REGISTRE.read_text(encoding="utf-8"))
    capacites = registre["capacites"]

    # 🔴 Le critere d exclusion est le TEMOIN, pas le composant.
    #
    # ⚠ Ma premiere version excluait sur le composant `aucun`, et elle laissait
    # passer `CAP-BUSINESS-COUT-D-INFERENCE-EVITE` : composant reel
    # (`business/cost_engine`), mais AUCUN temoin. Un actif la portait donc, et
    # une absence devenait presentable. Le registre dit lui-meme la difference :
    # `qualification == "non_qualifie"` signifie « declaree, NON comptabilisee ».
    sans_temoin = {
        str(c["id"]) for c in capacites if c["qualification"] == "non_qualifie"
    }

    # 🔴 Derivation du lien. Toute capacite dont le composant ne tombe dans
    # aucun actif est signalee, et le script REFUSE d ecrire.
    par_actif: dict[str, list[str]] = {}
    orphelines: list[tuple[str, str]] = []
    exclues: list[tuple[str, str]] = []
    for capacite in capacites:
        composants = [x.strip() for x in str(capacite["composant"]).split(",")]
        cibles = {
            COMPOSANT_VERS_ACTIF[c] for c in composants if c in COMPOSANT_VERS_ACTIF
        }
        if str(capacite["id"]) in sans_temoin:
            # 🔴 Declaree mais SANS temoin : aucun actif ne la porte, quel que
            # soit son composant. Le registre ne la compte pas ; le catalogue
            # ne la possede pas.
            exclues.append((str(capacite["id"]), "sans temoin -- non comptabilisee"))
            continue
        if not cibles:
            if all(c in COMPOSANTS_SANS_ACTIF for c in composants):
                exclues.append((str(capacite["id"]), composants[0]))
                continue
            orphelines.append((str(capacite["id"]), ", ".join(composants)))
            continue
        for cible in sorted(cibles):
            par_actif.setdefault(cible, []).append(str(capacite["id"]))

    if orphelines:
        print("🔴 CAPACITES ORPHELINES -- aucun actif ne les porte :")
        for identifiant, composant in orphelines:
            print(f"   {identifiant:46} composant = {composant!r}")
        print(
            "\nAjouter l actif, ou declarer le composant dans "
            "COMPOSANTS_SANS_ACTIF avec sa raison. Rien n est ecrit."
        )
        return 1

    actifs: list[dict[str, object]] = []
    for modele in ACTIFS:
        entree = dict(modele)
        portees = sorted(par_actif.get(str(modele["id"]), []))
        if portees:
            entree["capacites"] = portees
            entree.pop("pourquoi_aucune_capacite", None)
        else:
            entree["capacites"] = []
        # 🔴 Les trois champs non techniques, ABSENTS DECLARES.
        entree["proprietaire"] = None
        entree["droits"] = None
        entree["cout_annuel_eur"] = None
        actifs.append(entree)

    document = {
        "document": "catalogue-des-actifs-technologiques",
        "schema_version": 1,
        "catalogue_version": VERSION_EN_SERVICE,
        "ce_que_ce_catalogue_est": (
            "Le catalogue canonique des actifs technologiques de NeoMundi : ce "
            "que NeoMundi POSSEDE. Chaque actif cite les capacites qu il "
            "porte, par leur identifiant stable `CAP-…` du registre."
        ),
        "ce_que_ce_catalogue_N_EST_PAS": [
            "🔴 Ce n est PAS le registre des capacites. Celui-la recense ce que "
            "NeoMundi SAIT FAIRE, adosse a des temoins. Celui-ci recense ce "
            "qui est POSSEDE, et porte en plus proprietaire, droits et couts.",
            "🔴 Ce n est PAS une valorisation. Aucun cout n est renseigne : ce "
            "sont des faits organisationnels, et les deviner serait pire qu un "
            "catalogue absent -- on s en servirait pour decider d une cession.",
            "⚠ Ce n est PAS un etat de deploiement. `en_service` dit qu un "
            "consommateur s en sert ; la seule autorite sur ce qui TOURNE "
            "reste l etiquette de l image du conteneur.",
        ],
        "le_lien_au_registre": {
            "sens": (
                "🔴 Le catalogue DEPEND du registre, jamais l inverse. Un actif "
                "cite des `CAP-…` ; une capacite ne connait aucun actif."
            ),
            "derivation": (
                "Les liens sont DERIVES du champ `composant` de chaque "
                "capacite, jamais ecrits a la main : un lien ecrit a la main "
                "serait une seconde source de verite."
            ),
            "verification": (
                "Tout `CAP-…` cite doit exister dans le registre charge, et "
                "une etape CI le controle. Un lien non verifie pourrit en "
                "silence."
            ),
            "registre_version": registre["registre_version"],
        },
        "ce_qui_MANQUE_a_ce_catalogue": [
            "🔴 `proprietaire` : absent sur les 17 actifs. C est une donnee "
            "organisationnelle, a declarer par le porteur du projet.",
            "🔴 `droits` : absent sur les 17 actifs. C est une donnee "
            "juridique -- licences, cessions, clauses de propriete.",
            "🔴 `cout_annuel_eur` : absent sur les 17 actifs. ⚠ `null` veut "
            "dire ABSENT, jamais zero : un cout nul serait une affirmation.",
        ],
        "actifs": actifs,
        "limites": [
            "⚠ Un depot peut porter PLUSIEURS actifs -- l API de mesure, le "
            "portail et les evaluateurs vivent dans le meme. Le catalogue le "
            "dit plutot que de les fondre en un seul actif.",
            f"🔴 {len(exclues)} capacite(s) ne sont portees par AUCUN actif a "
            "dessein : elles sont DECLAREES au registre et SANS temoin "
            "resolvable, donc non comptabilisees. Un actif qui les porterait "
            "rendrait une absence presentable. ⚠ Le critere est le TEMOIN, pas "
            "le composant : une premiere version excluait sur le composant et "
            "laissait passer une capacite sans temoin dont le composant "
            "existait.",
            "⚠ Ce catalogue recense les actifs TECHNOLOGIQUES. Il ne recense "
            "ni les actifs documentaires (audits, decisions), ni les actifs "
            "commerciaux (pilotes, contrats clients).",
        ],
    }

    rendu = json.dumps(document, ensure_ascii=False, indent=2) + "\n"
    if arguments.verifier:
        if not SORTIE.is_file():
            print(f"🔴 ABSENT : {SORTIE.relative_to(RACINE)}")
            return 2
        if SORTIE.read_text(encoding="utf-8") == rendu:
            print(f"🟢 A JOUR : {SORTIE.relative_to(RACINE)}")
            return 0
        print(f"🔴 DERIVE : {SORTIE.relative_to(RACINE)} ne correspond plus")
        return 1

    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    SORTIE.write_text(rendu, encoding="utf-8", newline="\n")
    print(f"{len(actifs)} actifs ecrits dans {SORTIE.relative_to(RACINE)}")
    print(f"capacites portees : {sum(len(a['capacites']) for a in actifs)}")  # type: ignore[arg-type]
    print(f"capacites exclues a dessein : {len(exclues)}")
    for identifiant, _ in exclues:
        print(f"   {identifiant}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
