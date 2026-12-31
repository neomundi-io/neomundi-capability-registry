# Registre canonique des capacités NeoMundi

Ce que NeoMundi sait **effectivement** faire, composant par
composant, avec pour chaque capacité un ou plusieurs **témoins résolvables**.

> 🔴 **Actif transversal.** Ce registre est **indépendant de tout référentiel
> réglementaire** : aucune capacité n'y est rattachée à un article, une clause
> ou une exigence, et un test l'interdit. Les produits — EU AI Act, ISO 42001,
> due diligence, AI Quality Assurance — **consomment** ce registre ; ils ne le
> définissent pas.

**État au 2026-12-01.**

| artefact | état |
|---|---|
| **registre** des capacités — `registre/` | **version en service `2026-12-02`** · 41 déclarées · 37 comptabilisées · 90 témoins résolus · 13 domaines · **8 voies de production** · 4 absences inscrites pour se voir |
| **catalogue** des actifs — `catalogue/` | 17 actifs · 37 capacités portées · 51 absences déclarées |
| **matrice** des topologies — `topologies/` | 10 intégrations · 34 topologies · 44 phases résolues · 12 démontrées en réel · 11 refus démontrés |

🔴 **Trois artefacts, trois autorités, une seule dépendance** : catalogue et
matrice **dépendent** du registre, jamais l'inverse, et un test l'interdit dans
les deux sens.

---

## 1. La porte, et pourquoi elle est dans le code

**Aucune capacité comptabilisée sans témoin résolvable.**

1. chaque témoin est **résolu** contre les artefacts copiés sous `temoins/` ;
2. un témoin qui ne résout pas fait **refuser le chargement**, en le nommant ;
3. une capacité **sans aucun témoin** est chargée, **listée**, et **non
   comptabilisée**.

### 🔴 Quatre défauts de nommage détectés avant la mise en place de la porte

| faute | ce qui s'est passé |
|---|---|
| `test_le_dossier_valide_contre_son_schema` | nom inexistant — le vrai est `..._assemble_VALIDE_contre_son_schema` |
| deux tests cités dans le **mauvais fichier** | le nom existait, le chemin non |
| `test_the_export_schema_is_explicit_not_a_dump` | nom **entièrement inventé** |
| `test_each_egress_channel_is_named_in_a_gate_call` | nom bon, chemin faux — `tests/` au lieu de `tests/test_core/` |

Une porte déclarative les aurait tous laissés passer.

## 2. Trois sortes de témoin, et pas de quatrième

| sorte | établit | n'établit **jamais** |
|---|---|---|
| `contrat_servi` | la surface existe au contrat que l'API **sert** | qu'une observation la renseigne |
| `cas_de_conformite` | un comportement est spécifié et outillé | que le paquet **distribué** le passe |
| `test` | une propriété est **nommée et surveillée** | que le test soit **vert** |

🔴 **Il n'existe pas de sorte `document`.** Un document qui affirme une capacité
n'en est pas le témoin — c'est `EVPACK-028`, où un module affirmait son
indépendance dans sa propre documentation sans l'avoir.

⚠ Chaque témoin porte `etablit` **et** `n_etablit_pas`, et le chargeur l'exige :
un témoin établit toujours moins que ce qu'on aimerait lui faire dire.

## 3. La **voie de production**, et pourquoi elle n'est pas déduite

Depuis la version **`2026-12-02`** (`schema_version` 2), chaque capacité déclare
sa **voie de production** : **ce qui doit exister** pour que son témoin soit
produisible chez un client donné.

| voie | ce qui doit exister | effectif |
|---|---|---|
| `moteur_de_mesure` | une observation, **quelle que soit** son origine | **18** |
| `campagne` | une campagne Station ou protocol-runner | 5 |
| `assemblage_de_dossier` | un dossier Evidence assemblé | 4 |
| `verification_de_dossier` | un dossier **déjà** assemblé | 4 |
| `aucune` | 🔴 rien : la capacité est **sans témoin** | 4 |
| `connecteur` | une intégration qui **soumet** | **2** |
| `surface_de_lecture` | une observation, qu'elle **transporte** sans la produire | 2 |
| `exploitation_de_plateforme` | rien de plus qu'un compte | 2 |

### 🔴 Pourquoi ce champ existe

La jointure P7 de `neomundi-evidence-coverage` avait besoin de cette donnée et
ne l'avait pas. Elle employait un **proxy**. **Mesure du défaut** : **onze**
exigences contributives sur quinze étaient dégradées alors qu'**aucune** ne
dépend de la voie `connecteur`. Le proxy sous-estimait, **en silence**.

🟢 **La donnée n'était pas absente : elle était NON STRUCTURÉE.** Le champ
`composant` nomme déjà le composant producteur des 41 capacités, en texte libre.

### ⚠ Et pourquoi elle est **déclarée** et non dérivée

| dériver de | pourquoi c'est faux, **mesuré** |
|---|---|
| `domaine` | `CAP-PROTO-CHAINE-SANS-NOMMER-DE-DATASET` est de domaine `station` et vient du **protocol-runner** ; `CAP-SDK-MESURER-SANS-JAMAIS-LEVER` est de domaine `sdk` et sa voie est celle d'un **connecteur**. Faux **deux** fois |
| `composant`, par sous-chaîne | 🔴 **`govern-v3` porte TROIS voies** — `moteur_de_mesure`, `exploitation_de_plateforme`, `aucune`. Trois réponses pour un préfixe |
| un `grep` | 🔴 la leçon payée sur l'instrumentation de CrewAI : trois conclusions tirées d'une recherche textuelle se sont révélées **fausses** |

Elle est donc **lue** sur `sait_faire`, `donnees_exploitees` et
`preuves_produites`, capacité par capacité.

### Les garde-fous, et ils tiennent dans les deux sens

- 🔴 **`aucune` est la voie des capacités SANS TÉMOIN, et d'elles seules.** Une
  capacité comptabilisée qui la porterait se présenterait comme improduisible ;
  une absence qui porterait une vraie voie se présenterait comme produisible ;
- 🔴 **aucune des huit voies n'est vide.** Une valeur inatteignable est du
  vocabulaire décoratif ;
- ⚠ **`None` n'est pas `aucune`.** Le premier dit *« ce registre ne le déclare
  pas »*, le second *« rien ne la produit »*. `Registre.voies_declarees` doit
  être lu **avant** d'interpréter une voie.

### La migration, et ce qu'elle **ne** change pas

🔴 **La version `2026-12-01` reste en place et reste chargeable** — une preuve
ne se modifie pas rétroactivement. Et un contrôle compare les deux versions
**champ par champ** : aucune capacité ajoutée ni retirée, aucun témoin modifié,
aucune qualification changée, sept décomptes identiques.

⚠ Sans ce contrôle, une révision de preuve pourrait voyager **cachée** dans une
migration de schéma.

### La version en service est déclarée **une seule fois**

`VERSION_EN_SERVICE` dans le paquet, et `racine_en_service()` pour le chemin.
⚠ Avant, la date était recopiée dans **quatorze** endroits — huit étapes de CI,
deux scripts, trois suites de tests. Une migration obligeait à les retrouver
tous, et en oublier un aurait chargé l'**ancienne** version en silence.

🔴 **Et un test l'interdit** : aucun script ne doit recopier un chemin de
version.

## 4. Les treize domaines

| domaine | capacités |
|---|---|
| `moteur_de_mesure` | 9 |
| `api` · `station` | 5 · 5 |
| `evidence_engine` · `verificateur` | 4 · 4 |
| `evaluateurs` · `provenance` | 2 · 2 |
| `sdk` · `mcp` · `integrations` · `control_tower` · `tracabilite` · `conservation` | 1 chacun |

⚠ Ce ne sont **pas** des couches : un domaine peut traverser plusieurs
composants, et un composant servir plusieurs domaines. Le découpage suit la
**question** qu'on pose au registre.

## 5. Les quatre absences, inscrites **pour** se voir

| capacité | pourquoi elle n'existe pas |
|---|---|
| `CAP-API-ENUMERER-UNE-PERIODE` | 🔴 `EVPACK-004` — la route appartient au portail et exige un JWT. Aucun dossier ne peut affirmer couvrir une **période** |
| `CAP-ANALYSER-LES-DONNEES-DE-SURVEILLANCE` | 🔴 NeoMundi collecte et documente ; il **n'analyse pas** |
| `CAP-CONSERVATION-ETABLIE` | 🔴 `EVPACK-008` — aucune conservation établie, aucune purge depuis mai 2026 |
| `CAP-BUSINESS-COUT-D-INFERENCE-EVITE` | le module se déclare *« currently unused in OBS-only mode »* |

⚠ **Une capacité inexistante qu'on n'écrit pas disparaît du raisonnement, et
l'absence cesse de se voir.**

### 🔴 Deux « coûts » qui ne se somment jamais

`cost_engine` transforme un **Delta-E** en coût d'**inférence** évité, par une
décision de gouvernance. L'effort **documentaire humain** évité est un objet
entièrement différent — c'est le lot `C05` du chantier Evidence Coverage. Les
deux portent le mot « coût ». Un test tient l'avertissement dans le registre.

## 6. Ce que ce registre n'est **pas**

🔴 **Ce n'est pas le catalogue de `neomundi-io/catalog-measurement-functions`.**
Celui-là est une carte d'**hypothèses** : les fonctions, launchers et cas d'usage
que la primitive de mesure *pourrait* engendrer, et un cadre pour les mettre à
l'épreuve. Celui-ci est **évidentiel** : ce qui **existe**, avec un témoin.

⚠ Les deux sont utiles et **ne doivent pas fusionner** — l'un regarde devant,
l'autre derrière.

Ce n'est pas non plus une **matrice de couverture réglementaire**, ni un
**rapport d'exécution**, ni un inventaire du **code**.

## 7. Collecter les témoins

Opération **humaine** : les dépôts sources sont privés et l'organisation ne porte
aucun secret inter-dépôts, donc la CI de ce dépôt ne peut pas les joindre.

```sh
python scripts/collecter_temoins.py \
    --depot api=/chemin/vers/backend \
    --depot station=/chemin/vers/neomundi-station \
    --contrat dossiers:schemas/_rgc-0.1.0.servi.json=rgc-0.1.0.servi.json \
    --conformite evidence_public:conformance/expected/
```

⚠ Sans source, il rend **`3`** et jamais `0` : un `0` faute d'avoir pu lire
signerait un accord jamais constaté.

### ⚠ Quatre conventions de test, et deux ont été trouvées en se cognant dedans

| composant | convention | trouvée comment |
|---|---|---|
| la plupart | `def test_*` | attendue |
| serveur MCP · Control Tower | `test(...)` / `it(...)` | prévue |
| `evidence-public` | `def cas_*` | 30 fichiers `test_*.py` et **zéro** `def test_` |
| `evidence-gateway` | `def controle_*` | 13 fichiers, **3** cas vus au premier jet |
| vérificateur Rust | `#[test] fn` | hors des deux familles précédentes |

🔴 **Chaque fois, l'outil ne rendait pas une erreur : il rendait moins de
témoins, en silence.** C'est le défaut le plus dangereux d'un collecteur, parce
qu'un registre qui manque de témoins paraît simplement plus modeste.

### 🔴 Et un **cinquième** angle mort, mesuré le 2026-12-01 : `async def`

Le motif Python ne reconnaissait que `def test_*`. Mesuré sur
`neomundi-integrations` : l'index porte **7** cas pour `agent-framework` alors
que le fichier en contient **21** — les **14** autres sont en
`async def test_`.

🟢 **Le motif est corrigé** et `tests/test_collecteur.py` le fige, dans les deux
sens : il accepte `async def`, et il n'accepte pas n'importe quoi.

🔴 **Les index déjà collectés ne sont PAS recollectés par cette correction** :
une recollecte exige les dix dépôts en local, et en lancer une sans les avoir
tous **viderait** les index des dépôts absents. L'effet est à la prochaine
collecte complète, et la matrice des topologies **nomme** cette lacune.

⚠ **Autre péremption nommée** : l'index est antérieur à la fusion de la PR #72
de `neomundi-integrations`, donc les **41** cas TypeScript de `n8n` n'y sont
pas. Ce n'est pas une convention manquante — le motif `.test.ts` existe — c'est
une date.

## 8. La matrice des topologies — `topologies/`

Le registre répond *« que sait faire NeoMundi ? »*. Il porte **une** capacité de
domaine `integrations`, et elle est **générique**.

🔴 **Elle ne dit rien de l'hôte.** Elle ne dit pas quelle topologie a été mesurée
contre la production, laquelle est refusée par conception, et laquelle n'a jamais
tourné. C'est le trou que la matrice remplit — un **axe différent**, pas une
redite.

| | registre | matrice |
|---|---|---|
| axe | composant → capacité | **intégration → topologie** |
| question | que sait faire NeoMundi | **où cela a-t-il été démontré** |
| témoin | nom de test, contrat servi, cas figé | **phase d'un relevé d'exécution réel** |

### 🔴 La porte : une qualification E2 ne s'extrapole pas

> Une topologie déclarée `e2` doit citer une **phase soumise** d'un relevé de
> qualification copié à l'octet. Sinon le chargement est refusé.

Et la réciproque compte autant : une topologie `non_teste` ne peut citer **aucun**
relevé. **18 contre-exemples** sous `tests/exemples/invalides/` l'exercent, et
chacun exige que le refus **nomme** le défaut.

⚠ **`non_supporte` et `non_teste` ne sont pas synonymes** : le premier est une
décision justifiée — et au niveau `e2`, un refus **éprouvé sur un appel réel** —
le second un blanc. Les confondre présente une ignorance comme un choix.

### La contre-épreuve vivante

`n8n` est **`e2` à son manifeste**, et sa topologie IA la plus répandue —
l'AI Agent avec son sous-nœud Chat Model — **n'est pas mesurable du tout**
(n8n#26302, close en *not planned*). Lire le manifeste et conclure « n8n est
mesuré » est exactement l'extrapolation que la porte refuse.

### Attribution des appels agentiques — campagne LangGraph du 2026-12-31

Complément expérimental à la capacité générique d’intégration, distinct de la qualification E2 du connecteur et du décompte canonique. Trois scénarios (séquentiel, branches parallèles, rejeu après échec contrôlé du nœud) : **6 appels, 6 reçus uniques, 6 relectures HTTP 200 persistées, 0 doublon, 0 absence, 0 attribution indéterminée**. Chevauchement réel : 217,4 ms. L’attribution repose sur une instance du gestionnaire, un journal de graphe indépendant et la jointure sur `client_trace_id`.

- [Protocole figé avant exécution](https://github.com/neomundi-io/protocol-runner/tree/6dd3f5f/campaigns/langgraph-attribution-001).
- [Résultats et périmètre](https://github.com/neomundi-io/protocol-runner/tree/14c7b7ffc8bffa6f448875bd074e45a3f4351761/campaigns/langgraph-attribution-001).
- [Qualification E2 publique distincte](https://github.com/neomundi-io/neomundi-integrations/blob/main/integrations/langchain/evidence/langgraph_ovh_e2_qualification_20261231T141735Z.json).

Limites : une répétition, deux branches, un modèle distant ; pas de démonstration de passage à l’échelle, de reproductibilité ni de vérification autonome. Le SDK 2.3.1 signale que la version de mesure 3.8.0 n’appartient pas à son périmètre vérifié. Ce relevé d’exécution n’est pas une quatrième sorte de témoin du registre : il est référencé ici sans ajouter de capacité comptabilisée ni promouvoir une topologie.

### Collecter les sources de la matrice

```sh
python scripts/collecter_sources_integrations.py --depot /chemin/vers/neomundi-integrations
python scripts/collecter_sources_integrations.py --verifier
```

⚠ **Deux sortes de copie, et elles n'établissent pas la même chose** : les
relevés d'exécution sont copiés **à l'octet**, les `INTEGRATION.yaml` sont
**transcrits** en JSON. La porte ne résout **que** contre les copies à l'octet —
une transcription est une lecture, elle ne témoigne de rien.

### Le raccord réglementaire

`contrats/neomundi.topologies-raccord-1.contrat.json` — **dix refus
obligatoires**, lus du contrat par `tests/test_contrat_de_raccord.py`. 🔴 Il n'a
**aucun implémenteur** à ce jour, et c'est la seule épreuve qui compte pour un
contrat partagé.

## 9. Aucune dépendance d'exécution

Pas une seule. **C'est ce qui fait du registre un actif et non une annexe.** La
première version vivait dans le paquet du moteur de couverture réglementaire :
un futur produit ISO aurait dû installer le moteur EU AI Act pour savoir ce que
NeoMundi sait faire. **La dépendance allait à l'envers.** Un test le verrouille.

## 10. Développement

```sh
python -m pytest -q
python -m ruff check .
python -m mypy src
```

## 11. Limites

- 🔴 Ce registre est **notre jugement** sur ce que nos témoins établissent. Il
  n'est relu par personne d'autre que son auteur ;
- 🔴 un nom de test établit qu'une propriété est **surveillée**, pas qu'elle est
  **verte**. Aucun témoin n'est un rapport d'exécution ;
- ⚠ **composants non couverts** : le SDK Python publié, le site public, la
  bibliothèque de contenus, les datasets groundés. Leur absence est une **lacune
  du registre**, pas une absence de capacité ;
- ⚠ le **Control Tower** est couvert par **six** fichiers de test hors
  `node_modules`, contre **19 881** fichiers de dépendances suivis
  (`EVPACK-011`). Son niveau de qualification doit se lire avec ce chiffre.

### Limites propres à la matrice des topologies

- 🔴 une phase résolue établit que le relevé **copié** porte cette phase avec ce
  statut. Elle n'établit pas que la campagne soit reproductible : c'est **E3**,
  et **aucune** intégration ne l'a ;
- 🔴 `demontre` n'est **jamais** `vérifiable par un tiers`. La facette
  `verification_autonome` vaut `non_demontre` ou `non_teste` partout — jamais
  `demontre` : `EVPACK-040` gèle l'émission du contrat RGC. Deux intégrations
  l'ont **mesuré** (n8n et adk, 4/4 HTTP 404) ; les huit autres ne l'ont pas
  regardé ;
- ⚠ **aucune** des dix intégrations n'a plus d'**un** fournisseur éprouvé en
  réel, et neuf sur dix l'ont éprouvé contre un **Ollama local**. Aucun
  fournisseur payé n'est couvert par une exécution réelle ;
- ⚠ les manifestes sont des **copies** : une dérive du dépôt source est
  possible, et la réconciliation est une opération **humaine** outillée.
