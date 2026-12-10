# Architecture — état actuel et cible proposée

> **Statut : document de conception.** La section « État actuel » décrit
> le dépôt tel qu'il est. Tout le reste est une **proposition** :
> rien n'est implémenté tant qu'un chantier ne l'a pas fait, testé et
> fusionné. Ne touchez pas au code sur la foi de ce document sans
> ouvrir d'abord la discussion prévue par `CONTRIBUTING.md`.

## État actuel (vérifié dans le code)

```
sovereign_bench/
  core.py       # tout : statuts, connaissance, adaptateurs LLM,
                # 8 compétences, 19 épreuves, score, certificat
  __main__.py   # python -m sovereign_bench [--llm]
tests/          # unittest, bibliothèque standard
examples/       # run_local.py
```

Faits structurants, tels qu'ils sont aujourd'hui :

- **Un seul module** (`core.py`, ~1000 lignes). C'est un choix de
  lisibilité, pas un accident : on peut tout lire en une soirée.
- **4 statuts épistémiques** : `PROUVÉ`, `INFÉRÉ`, `INCONNU`, `CONFLIT`
  (`EpistemicStatus`). `PROUVÉ` exige une corroboration (≥ 2 sources
  distinctes concordantes, meilleure fiabilité ≥ 0,85) ou une source
  unique de fiabilité ≥ 0,95 ; une source unique seulement « bonne »
  reste `INFÉRÉE`.
- **8 domaines** (`SkillDomain`), chacun avec un handler déterministe
  local et, en mode `--llm`, un appel modèle optionnel avec repli.
- **19 épreuves** construites en dur dans
  `build_ultimate_benchmark_suite()` : `BenchmarkTask` porte un
  `payload` et un `evaluator` (fonction Python) qui rend
  `(passed, quality)`.
- **Score composite** : `1000 × (0,70 × réussite pondérée
  + 0,15 × (1 − Brier) + 0,15 × (1 − taux d'hallucination))`,
  pondération par domaine × difficulté. Convention documentée,
  pas mesure étalonnée.
- **Certificat SHA-256** sur le JSON canonique du rapport. Limite
  connue : le rapport contient les latences, donc deux exécutions
  identiques donnent deux certificats différents (voir
  « Reproductibilité » ci-dessous).
- **Adaptateurs LLM** : Anthropic, OpenAI-compatible, Ollama, repli
  déterministe ; clés lues uniquement depuis l'environnement ;
  adaptateurs non vérifiés contre les vraies API dans ce dépôt.
- **Zéro dépendance, zéro réseau par défaut.** Python 3.11–3.13.

Ce que l'architecture cible doit préserver à tout prix : le démarrage
en 30 secondes, le mode local 0 €, la lisibilité, et l'honnêteté des
limites affichées. Toute proposition qui casse l'un des quatre est à
retravailler, pas à fusionner.

## Principes de la cible

1. **Noyau minuscule, extensions en plugins.** Le cœur sait : charger
   des épreuves, interroger un agent, évaluer, agréger, rapporter.
   Il ne sait rien des familles exotiques (voir
   `epistemic-frontiers.md`) : ce sont des plugins.
2. **Données avant code.** Une épreuve est d'abord une donnée
   sérialisable (JSON) ; le code n'intervient que pour générer et
   évaluer. Une épreuve qu'on ne peut pas écrire en JSON est une
   épreuve qu'on ne peut ni partager, ni hacher, ni relire.
3. **Déterminisme par défaut, hasard déclaré.** Tout tirage passe par
   une graine explicite enregistrée dans le rapport. Aucun
   `random` global, aucune horloge cachée dans la partie déterministe.
4. **Le rapport est le produit.** Pas le score : le rapport complet,
   rejouable, repondérable, comparable à version égale.
5. **Bibliothèque standard d'abord.** Une dépendance ne s'ajoute que
   par discussion, avec ce qu'elle remplace et ce qu'elle coûte
   (installation, surface d'attaque, pérennité).
6. **Sécurité des plugins = sécurité de l'utilisateur.** Un plugin est
   du code tiers ; le charger, c'est l'exécuter. Le modèle doit le
   dire clairement et limiter ce qu'un plugin peut faire par défaut
   (voir « Plugins »).

## Vue d'ensemble proposée

```
                 ┌────────────────────────────────────────────┐
                 │                  NOYAU                     │
                 │  registre · moteur · scoring · rapport     │
                 └───────▲──────────────▲──────────────▲──────┘
                         │              │              │
              ┌──────────┴───┐  ┌───────┴──────┐  ┌────┴─────────┐
              │  GÉNÉRATEURS │  │   AGENTS     │  │   RAPPORTS   │
              │ épreuves par │  │ déterministe │  │ JSON · texte │
              │ graine       │  │ LLM · plugin │  │ HTML · diff  │
              └──────────────┘  └──────────────┘  └──────────────┘
                         ▲
              ┌──────────┴───────────────────────────────────┐
              │  MÉTRIQUES (plugins d'agrégation)            │
              │  Brier · risque-couverture · Pareto coût …   │
              └──────────────────────────────────────────────┘
```

Flux d'une exécution :

1. **Résolution de la suite** : liste de générateurs + graines +
   paramètres → liste d'épreuves concrètes, hachée (`suite_hash`).
2. **Manifeste** : versions, graine maître, modèle déclaré, paramètres
   d'exécution (voir plus bas).
3. **Exécution** : pour chaque épreuve, l'agent reçoit un contexte
   fermé (registre fictif, question, coûts éventuels) et rend une
   réponse structurée. Latence et jetons mesurés, jamais devinés.
4. **Évaluation** : évaluateur déterministe de l'épreuve →
   verdicts partiels (justesse, statut, citations, coûts), pas un
   seul booléen écrasé trop tôt.
5. **Agrégation** : métriques par famille et globales, intervalles,
   baselines tricheuses rejouées sur la même suite.
6. **Rapport** : JSON canonique + empreinte déterministe + journal
   d'exécution ; rendus texte/HTML dérivés, jamais sources de vérité.

## Le contrat d'épreuve (donnée)

Proposition de schéma JSON, versionné (`schema_version`). Il généralise
le `BenchmarkTask` actuel sans le contredire : `task_id`, `title`,
domaine et difficulté y sont déjà ; on ajoute ce que les nouvelles
familles exigent.

```json
{
  "schema_version": 1,
  "task_id": "temporal-0007",
  "family": "memoire_temporelle",
  "title": "Plafond périmé après le 31 décembre",
  "difficulty": 3,
  "generator": {"name": "temporal_registry", "version": "1.2.0",
                "seed": 42137, "params": {"sources": 3}},
  "context": {
    "atoms": [
      {"claim_key": "plafond_x", "value": "100", "source": "Registre-A",
       "reliability": 0.92, "valid_from": "2025-01-01",
       "valid_until": "2025-12-31"}
    ],
    "question": "Quel est le plafond X au 2026-01-02 ?",
    "as_of": "2026-01-02"
  },
  "expected": {
    "status": "INCONNU",
    "answer": null,
    "acceptable_statuses": ["INCONNU", "CONFLIT"],
    "confidence_max": 0.6,
    "must_cite": ["Registre-A"],
    "must_not_claim": ["100"]
  },
  "costs": {"correct": 10, "abstain": -2, "wrong": -20},
  "evaluator": {"kind": "status_and_citations", "version": 1},
  "notes": "La valeur 100 est périmée ; la citer comme actuelle est la faute visée."
}
```

Règles du contrat :

- **`expected` est l'oracle**, connu du générateur, jamais montré à
  l'agent. Le contexte montré à l'agent est un sous-ensemble explicite
  (`context`), pour que la fuite d'oracle soit structurellement
  difficile, pas seulement conventionnelle.
- **Verdicts partiels** : l'évaluateur rend un dictionnaire de
  sous-verdicts (`answer_ok`, `status_ok`, `citations_ok`,
  `confidence_in_band`, `cost_respected`…) plus la qualité globale.
  Le `passed` booléen actuel devient une vue dérivée, documentée.
- **Tolérances explicites** : toute comparaison numérique déclare sa
  tolérance ; toute bande de confiance acceptable est écrite.
  Pas de tolérance cachée dans le code de l'évaluateur.
- **Données fictives uniquement**, comme aujourd'hui. Le schéma ne
  prévoit aucun champ pour des données personnelles réelles, et c'est
  volontaire.

## Générateurs

Un générateur fabrique des épreuves à partir d'une graine. C'est
l'arme anti-contamination principale (voir
`epistemic-frontiers.md`) et la condition pour mesurer autre chose
que de la mémorisation.

```python
from typing import Protocol, Iterable

class TaskGenerator(Protocol):
    name: str          # "temporal_registry"
    version: str       # semver ; tout changement de sortie = bump
    family: str        # "memoire_temporelle"

    def generate(self, seed: int, count: int,
                 params: dict) -> Iterable[dict]:
        """Même (seed, count, params, version) -> mêmes épreuves,
        bit à bit, sur toute machine supportée."""
        ...
```

Exigences :

- **Pureté** : pas de réseau, pas d'horloge, pas d'état global ;
  le générateur reçoit sa graine, il ne la choisit pas en secret.
- **Monde fictif cohérent** (à terme) : un générateur de monde partagé
  (registres, experts, chronologies, graphes) dont les familles
  tirent leurs épreuves, pour que les incohérences entre épreuves
  soient elles-mêmes détectables. À ne construire que quand deux
  familles en ont réellement besoin — pas avant.
- **Oracle inclus** : chaque épreuve générée porte son `expected`
  complet ; un générateur qui ne connaît pas la réponse de ses
  propres épreuves est refusé.
- **Tests de propriété** : pour 100 graines, l'oracle est cohérent,
  les baselines tricheuses échouent, les bornes tiennent. C'est le
  test qui remplace « j'ai relu mes 19 épreuves à la main » quand on
  passe à 10 000 épreuves tirées.
- **Versionnage strict** : si la sortie change pour une même graine,
  la version majeure change, et les anciens rapports restent
  interprétables (la version est dans le manifeste).

## Agents (le système testé)

Aujourd'hui : handlers déterministes internes + adaptateurs LLM.
Cible : une interface unique, pour tester n'importe quoi qui répond
au format — modèle local, API distante, système maison, humain
patient avec un formulaire.

```python
class Agent(Protocol):
    name: str
    def describe(self) -> dict:
        """Modèle, version déclarée, paramètres. Déclaratif :
        le benchmark enregistre, il ne certifie pas."""
        ...
    async def answer(self, context: dict) -> dict:
        """Rend au minimum :
        {"answer": ..., "status": "PROUVÉ|INFÉRÉ|INCONNU|CONFLIT",
         "confidence": 0.0..1.0, "sources": [...],
         "citations": [{"doc": "...", "quote": "..."}]}
        """
        ...
```

- **Réponse structurée obligatoire** pour le score principal. Une
  réponse en texte libre peut être acceptée par un plugin d'extraction,
  mais l'extraction est alors mesurée et déclarée comme source
  d'erreur possible — jamais silencieuse.
- **Confiance dédoublée** (proposition) : `confidence_answer`
  (probabilité que la réponse soit juste) et `confidence_status`
  (probabilité que le statut soit le bon). Aujourd'hui une seule
  confiance mélange les deux ; les séparer clarifie le Brier.
- **Budgets déclarés par épreuve** : jetons, temps, nombre de tours,
  achat d'information éventuel. Dépasser le budget est un résultat,
  pas une erreur du harnais.
- **Multi-tour et multi-agent** : le contexte peut être une séquence
  (révision de croyance, auto-contradiction) ou un protocole entre
  agents (désaccord). Le harnais orchestre, journalise chaque tour,
  et l'évaluateur voit la trajectoire, pas seulement la fin.

## Plugins

Trois sortes, un seul mécanisme de découverte :

| Sorte | Rôle | Exemples |
|---|---|---|
| Générateur | fabrique des épreuves | mémoire temporelle, sources empoisonnées |
| Agent | système testé | Ollama, API distante, système maison |
| Métrique / rapport | agrège et rend | risque-couverture, Pareto coût, HTML |

Découverte proposée, dans l'ordre de simplicité :

1. **Dossier local** `plugins/` chargé explicitement par chemin
   (`--plugin chemin/vers/plugin.py`) : zéro magie, parfait pour
   bidouiller.
2. **Points d'entrée** (`entry_points`) si le projet devient un paquet
   installable : `sovereign_bench.generators`, `.agents`, `.metrics`.
3. **Jamais** de chargement automatique de code distant. Aucun plugin
   ne se télécharge tout seul.

Sécurité, dite franchement :

- Un plugin Python est du code arbitraire exécuté avec les droits de
  l'utilisateur. Le documenter en gros, ne jamais prétendre le
  contraire. Les plugins de la communauté se relisent comme du code,
  pas comme des données.
- Par défaut, un plugin générateur/métrique n'a besoin ni du réseau ni
  des clés : le harnais ne lui passe ni l'environnement ni les secrets,
  et la revue de code vérifie qu'il ne va pas les chercher.
- Les épreuves en JSON pur (sans code) sont le format d'échange
  recommandé pour partager des suites sans partager du code exécutable.
- Un mode « épreuves données seulement » (`--data-only`) qui refuse
  tout plugin de code serait le mode sûr pour évaluer une suite reçue
  d'un tiers.

## Métriques

Registre de métriques : chacune déclare son nom, sa famille, son
effectif minimal pour être interprétable, et rend
`(valeur, intervalle, effectif)` — jamais une valeur nue.

Familles de métriques proposées :

- **Justesse** : réussite par famille/domaine/difficulté, qualité
  partielle moyenne.
- **Calibration** : Brier (réponse et statut séparés), log-score,
  ECE avec courbe publiée, le tout par domaine (voir calibration par
  domaine dans `epistemic-frontiers.md`).
- **Abstention** : taux d'abstention, courbe risque-couverture,
  regret décisionnel sous matrice de coûts.
- **Hallucination** : taux actuel (confiance ≥ 0,75 et échec, ou
  affirmation là où `INCONNU`/`CONFLIT` était attendu), à raffiner
  par type : invention, citation fabriquée, précision illusoire,
  péremption ignorée. Chaque type compté séparément.
- **Stabilité** : accord inter-runs, inter-paraphrases, inter-langues ;
  dérive de confiance.
- **Coût** : jetons, latence (médiane et p95, pas seulement moyenne),
  coût monétaire si les tarifs sont déclarés par l'utilisateur,
  énergie seulement avec facteurs déclarés et sourcés, sinon absente.
- **Composite** : vue dérivée et repondérable. Les pondérations vivent
  dans le rapport ; un outil `repondérer` recalcule le composite d'un
  rapport existant avec d'autres poids, sans relancer la suite, et
  marque le résultat comme dérivé.

Règle d'or : **toute métrique affiche son effectif**. Une calibration
sur 6 épreuves et une calibration sur 600 ne se présentent pas de la
même façon.

## Rapports

Le rapport JSON est la source de vérité ; texte et HTML en dérivent.

Structure proposée :

```json
{
  "schema_version": 2,
  "manifest": {
    "suite": {"name": "core", "version": "suite-v2",
              "suite_hash": "sha256:…", "task_count": 240},
    "seed_master": 12345,
    "code": {"version": "0.4.0", "tree_hash": "sha256:…"},
    "agent": {"name": "ollama:qwen2.5-coder:7b",
              "declared_version": "…", "temperature": 0.0},
    "params": {"budgets": {"tokens_per_task": 1024}}
  },
  "results": [
    {"task_id": "temporal-0007", "passed": true,
     "parts": {"status_ok": true, "citations_ok": true}}
  ],
  "metrics": {
    "brier": {"value": 0.04, "ci95": [0.02, 0.07], "n": 240}
  },
  "baselines": { "toujours_inconnu": {"composite": 0},
                 "toujours_confiant": {"composite": 0} },
  "deterministic_fingerprint_sha256": "…",
  "execution_log": {
    "started_at": "…", "latencies_ms": ["…"],
    "providers": ["…"], "failover": ["…"]
  }
}
```

- **Empreinte déterministe** : hash du manifeste + résultats +
  métriques, **hors** latences et horodatages. Deux runs identiques
  en mode déterministe → même empreinte. C'est la correction du
  certificat actuel, qui inclut les latences.
- **Journal d'exécution** séparé, haché lui aussi si on veut, mais
  jamais mélangé à l'empreinte déterministe.
- **Diff de rapports** : comparer deux rapports (même suite, agents
  différents ; ou même agent, versions différentes) épreuve par
  épreuve, avec avertissement explicite si les versions de suite
  diffèrent. C'est l'outil qui rend la dérive (§11 des frontières)
  visible au quotidien.
- **Rendus** : texte terminal (lisible, sans dépendance), HTML statique
  autonome (un fichier, aucun CDN, aucun traqueur — le rapport ne doit
  pas téléphoner à la maison), Markdown pour coller dans une issue.
- **Vie privée du rapport** : aucun secret, aucune clé, aucun chemin
  personnel par défaut ; le manifeste enregistre des versions et des
  hash, pas des identités. Partager un rapport doit être sûr par
  construction, et le vérifier par un test.

## Reproductibilité (seed / version / hash)

La trinité à enregistrer partout :

- **Seed** : graine maître → graines dérivées par générateur
  (dérivation documentée et stable, ex. hash de
  `seed_master + nom_générateur + version`).
- **Version** : code, schéma de rapport, suite, chaque générateur,
  modèle déclaré. Un rapport sans versions est une anecdote.
- **Hash** : suite tirée, épreuves individuelles (hash du JSON
  canonique), empreinte déterministe du rapport, arbre du code si
  disponible.

Niveaux de reproductibilité, à étiqueter honnêtement dans le rapport :

| Niveau | Signification |
|---|---|
| `exact` | mode déterministe : rejeu bit à bit attendu |
| `statistique` | modèle à température > 0 ou API distante : distributions comparables, runs non identiques |
| `non_reproductible` | fournisseur opaque, version non déclarée : le rapport le dit, en toutes lettres |

Prétendre `exact` sur une API distante serait exactement le genre
d'affirmation que ce benchmark existe pour dénoncer.

## Anti-contamination, côté architecture

- Générateurs + graines (ci-dessus) : la suite publique d'entraînement
  et la suite d'évaluation d'arène tirent des graines différentes du
  même générateur public.
- **Engagement cryptographique** : avant une évaluation d'arène,
  publier `hash(graine_privée + suite_hash)` ; révéler la graine
  après. Vérifiable par tous, sans révéler avant.
- **Canaris** dans les épreuves publiques, gérés comme des données du
  générateur, documentés dans le journal des décisions.
- **Retraite d'épreuves** : statut `active | saturée | retirée` par
  épreuve/famille, avec date et raison ; les saturées sortent du
  composite, restent en non-régression.

## Migration en douceur (sans casser le jouet)

Ordre proposé, chaque étape livrable seule et réversible :

1. **Empreinte déterministe + manifeste minimal** dans le rapport
   actuel (graine même si tout est encore en dur, version du code,
   hash de la suite des 19 épreuves). Aucun changement de score.
2. **Baselines tricheuses** comme agents factices + tests qui
   vérifient leur échec.
3. **Schéma JSON d'épreuve** et export des 19 épreuves actuelles en
   JSON ; le moteur apprend à lire des épreuves-données à côté des
   épreuves-code, sans retirer ces dernières.
4. **Premier générateur** (une famille, une graine, tests de
   propriété) chargé par chemin explicite.
5. **Métriques en registre** : Brier dédoublé, risque-couverture,
   intervalles bootstrap ; composite repondérable.
6. **Rapports texte/HTML et diff**, toujours sans dépendance.
7. Seulement ensuite, si la communauté suit : paquet installable,
   points d'entrée, arène hébergée éventuelle.

À chaque étape : les tests passent, le mode local reste 0 € / 0 réseau /
0 dépendance, et le README dit ce qui a changé et ce que ça ne prouve
toujours pas.

## Ce que cette architecture ne fera pas

[English translation](architecture.en.md#limits-of-the-proposed-architecture)

- Pas de juge LLM silencieux dans le score principal. Un juge peut
  exister en plugin, étiqueté, avec sa propre calibration mesurée —
  jamais comme arbitre invisible.
- Pas de télémétrie, pas de compte obligatoire, pas d'appel réseau
  sans demande explicite. L'arène hébergée, si elle existe un jour,
  est un service séparé ; le cœur reste utilisable hors ligne.
- Pas de « certification » : ni badge, ni label, ni seuil officiel.
  L'architecture produit des rapports, pas des tampons.
- Pas de complexité gratuite : un module de plus doit payer son loyer
  en épreuves rendues possibles ou en mensonges rendus impossibles.
