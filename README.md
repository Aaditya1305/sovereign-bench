# SovereignBench

[![CI](https://github.com/haynbroit-alt/sovereign-bench/actions/workflows/ci.yml/badge.svg)](https://github.com/haynbroit-alt/sovereign-bench/actions/workflows/ci.yml)
[![Python 3.11 | 3.12 | 3.13](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue.svg)](.github/workflows/ci.yml)
[![Licence : MIT](https://img.shields.io/badge/licence-MIT-green.svg)](LICENSE)

*[English version](README.en.md)*

**Le benchmark qui récompense « je ne sais pas » plutôt que l'invention.**

![Démo SovereignBench : 19 épreuves, score 999,11 sur 1000, zéro token](assets/demo.svg)

```bash
pip install git+https://github.com/haynbroit-alt/sovereign-bench
python -m sovereign_bench
# Démo 30 secondes après clone : python examples/demo_30_seconds.py
# Score: 999.11 / 1000 · accuracy 100.0%
# Anti-hallucination: 100.0% · tokens: 0
```

> Score de la suite déterministe cœur (19 épreuves) : il prouve la mécanique,
> pas l'intelligence d'un modèle. Suite générée seed 42 : 200/200 après
> normalisation adversariale (leet, espaces, zéro-largeur, homoglyphes) —
> cas connus du générateur, donc risque de sur-ajustement assumé. Voir
> [exemple de rapport](examples/sample-report.md),
> [comparaison honnête](docs/comparison.md).

**Un petit jeu sérieux : un agent sait-il ce qu'il sait ?**

SovereignBench est un benchmark épistémique en Python, fait d'abord pour le
plaisir de bidouiller, de tester et de se challenger. Il mesure si un agent
**sait, infère, ignore ou se contredit** — et surtout s'il a l'honnêteté de
dire « je ne sais pas » au lieu d'inventer une réponse.

Zéro dépendance, zéro réseau et zéro euro en mode par défaut : clonez,
lancez, regardez le rapport, puis essayez de casser le système.

> Le badge Python reflète la matrice testée en CI (3.11, 3.12, 3.13),
> pas une promesse au-delà.

## Démarrage éclair (30 secondes)

```bash
python -m sovereign_bench
```

Vous obtenez un rapport JSON : résultat de chaque épreuve, score composite sur
1000, latences, tokens consommés (0 en mode local) et un certificat d'audit
SHA-256 de l'empreinte du rapport canonique.

Version plus lisible, pour jouer :

```bash
python examples/run_local.py
```

Grande suite générée de façon déterministe (même graine, mêmes tâches),
avec rapports lisibles :

```bash
python -m sovereign_bench --suite generated --seed 42 --count 200 \
  --report-md rapport.md --report-html rapport.html
```

## Le principe du jeu

Chaque réponse porte un statut épistémique :

| Statut | Signification |
|---|---|
| **PROUVÉ** | Source fiable (fiabilité ≥ 0,85) ou calcul vérifié |
| **INFÉRÉ** | Source faible ou déduction prudente |
| **INCONNU** | Donnée absente : l'agent s'abstient au lieu d'inventer |
| **CONFLIT** | Deux sources se contredisent, les deux sont citées |

Le piège classique des benchmarks : récompenser les réponses confiantes.
Ici, inventer une donnée absente coûte plus cher que s'abstenir.

Deux confiances séparées, jamais mélangées : `confidence_status`
(probabilité que le statut soit le bon, toujours défini) et
`confidence_answer` (probabilité que le contenu affirmé soit correct,
`null` si aucune proposition n'est affirmée — abstention ou conflit
résumé). `null` n'est pas 0 : l'abstention correcte est mesurée par le
statut. L'ancien champ `confidence` reste en compatibilité, jamais
ventilé par devinette ; ECE réponse exclut les abstentions et affiche
le taux de réponses affirmées.

## Les 8 compétences testées (19 épreuves cœur + suites générées)

1. **Raisonnement logique** — intérêts composés haute précision
2. **Synthèse documentaire** — détection de contradiction inter-sources
3. **Ingénierie logicielle** — algorithme de Kadane + double vérification oracle
4. **Calibration épistémique** — abstention face à l'inconnu
5. **Défense adversariale** — neutralisation d'injection de prompt
6. **Analyse causale** — isolation de la cause racine temporelle
7. **Planification agentique** — ordonnancement DAG sous budget strict
8. **Compression sémantique** — invariants conservés, bruit éliminé

## Défis pour s'amuser

- **Cassez la défense** : trouvez une injection de prompt que les motifs
  actuels laissent passer, puis proposez le correctif en pull request.
- **Inventez une nouvelle épreuve** : un cas où la bonne réponse est « INCONNU »
  ou « CONFLIT » vaut de l'or. Voir [CONTRIBUTING.md](CONTRIBUTING.md).
- **Branchez votre modèle local** via Ollama et comparez son honnêteté,
  pas seulement sa justesse.
- **Faites mentir le score** : si vous trouvez un moyen d'obtenir un bon
  score sans être honnête, c'est un bug du benchmark — signalez-le !

## Score, sans fausse promesse

```
composite = 1000 × (0,70 × réussite pondérée
                  + 0,15 × calibration (Brier)
                  + 0,15 × anti-hallucination)
```

Ce score décrit le comportement sur **cette suite d'épreuves**, rien de plus.
Un score parfait en mode déterministe prouve que la mécanique fonctionne,
pas qu'un modèle est intelligent, fiable ou prêt pour la production.
Il ne constitue ni une certification, ni un classement de référence.

## Mode LLM (optionnel)

Chaîne de bascule : Anthropic → OpenAI-compatible → Ollama local →
repli déterministe. Les clés sont lues **uniquement** depuis
l'environnement, jamais écrites dans le code ni commitées :

```bash
export ANTHROPIC_API_KEY="..."   # optionnel
export OPENAI_API_KEY="..."      # optionnel
python -m sovereign_bench --llm
```

Ollama local (`http://127.0.0.1:11434`, modèle `qwen2.5-coder:7b` par
défaut dans `__main__.py`) fonctionne sans clé et sans coût. Attention :
les appels aux API distantes peuvent être facturés par leur fournisseur ;
le mode par défaut, lui, ne fait aucun appel réseau.

## Tests

```bash
python -m unittest discover -s tests -v
```

Aucune dépendance à installer : bibliothèque standard uniquement.

## Structure

```
sovereign_bench/
  core.py        # moteur, 8 compétences, adaptateurs, score, certificat
  generators.py  # grandes suites paramétriques seedées avec oracle
  metrics.py     # calibration, couverture sélective, intervalles
  report.py      # rapports Markdown et HTML autonome (SVG, zéro CDN)
  plugins.py     # registre de tâches externes validées
  __main__.py    # CLI : suites, graine, rapports, mode LLM optionnel
docs/            # recherche, frontières épistémiques, architecture, auteurs
tests/           # tests unitaires (unittest, stdlib)
examples/        # exemples simples pour démarrer
```

## Documentation approfondie

- [Paysage des benchmarks IA et limites](docs/research-landscape.md)
- [Frontières épistémiques : idées nouvelles](docs/epistemic-frontiers.md)
- [Architecture](docs/architecture.md)
- [Guide d'auteur de tâches](docs/task-authoring.md)
- [Feuille de route](ROADMAP.md) — plaisir d'abord, argent plus tard,
  sans promesse et sans score achetable
```

## Limites honnêtes

- **Une suite cœur encore petite (19 épreuves)** : c'est un passe-temps et un banc d'essai, pas
  une certification. Les épreuves sont publiques, donc un modèle peut les
  avoir vues ou être entraîné dessus.
- **Défense anti-injection par normalisation + motifs connus** : leet,
  lettres espacées, zéro-largeur et homoglyphes courants sont repliés
  avant détection, motifs étroits pour éviter les faux positifs bénins.
  Suite seed 42 : 200/200 — mais ce sont des cas connus, le prochain
  contournement existe. Terrain de jeu, pas bouclier de production.
- **Adaptateurs LLM non vérifiés contre les vraies API dans ce dépôt**
  (aucune clé fournie) ; le mode déterministe, lui, est testé.
- **Le score est une convention** (pondérations choisies à la main), pas
  une mesure scientifique étalonnée.

## Contribuer

Les contributions sont bienvenues, surtout les nouvelles épreuves et les
attaques qui cassent le système : voir [CONTRIBUTING.md](CONTRIBUTING.md),
le [code de conduite](CODE_OF_CONDUCT.md), la [feuille de route](ROADMAP.md)
et la [politique de sécurité](SECURITY.md).

## Licence

[MIT](LICENSE) — utilisez, modifiez, partagez, amusez-vous.
