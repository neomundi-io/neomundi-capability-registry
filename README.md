# Registre canonique des capacités NeoMundi

**PRIVÉ.** Ce que NeoMundi sait **effectivement** faire, composant par
composant, avec pour chaque capacité un ou plusieurs **témoins résolvables**.

> 🔴 **Actif transversal.** Ce registre est **indépendant de tout référentiel
> réglementaire** : aucune capacité n'y est rattachée à un article, une clause
> ou une exigence, et un test l'interdit. Les produits — EU AI Act, ISO 42001,
> due diligence, AI Quality Assurance — **consomment** ce registre ; ils ne le
> définissent pas.

**État au 2026-12-01 : 41 capacités déclarées · 37 comptabilisées · 90 témoins
résolus · 13 domaines · 4 absences inscrites pour se voir.**

---

## 1. La porte, et pourquoi elle est dans le code

**Aucune capacité comptabilisée sans témoin résolvable.**

1. chaque témoin est **résolu** contre les artefacts copiés sous `temoins/` ;
2. un témoin qui ne résout pas fait **refuser le chargement**, en le nommant ;
3. une capacité **sans aucun témoin** est chargée, **listée**, et **non
   comptabilisée**.

### 🔴 Elle a servi quatre fois, sur les témoins de son propre auteur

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

## 3. Les treize domaines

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

## 4. Les quatre absences, inscrites **pour** se voir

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

## 5. Ce que ce registre n'est **pas**

🔴 **Ce n'est pas le catalogue de `neomundi-io/catalog-measurement-functions`.**
Celui-là est une carte d'**hypothèses** : les fonctions, launchers et cas d'usage
que la primitive de mesure *pourrait* engendrer, et un cadre pour les mettre à
l'épreuve. Celui-ci est **évidentiel** : ce qui **existe**, avec un témoin.

⚠ Les deux sont utiles et **ne doivent pas fusionner** — l'un regarde devant,
l'autre derrière.

Ce n'est pas non plus une **matrice de couverture réglementaire**, ni un
**rapport d'exécution**, ni un inventaire du **code**.

## 6. Collecter les témoins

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

## 7. Aucune dépendance d'exécution

Pas une seule. **C'est ce qui fait du registre un actif et non une annexe.** La
première version vivait dans le paquet du moteur de couverture réglementaire :
un futur produit ISO aurait dû installer le moteur EU AI Act pour savoir ce que
NeoMundi sait faire. **La dépendance allait à l'envers.** Un test le verrouille.

## 8. Développement

```sh
python -m pytest -q
python -m ruff check .
python -m mypy src
```

## 9. Limites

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
