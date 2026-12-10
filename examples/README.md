# Exemples

Des points de départ simples pour jouer avec SovereignBench, sans rien
installer (bibliothèque standard uniquement).

## `run_local.py` — le benchmark déterministe, en lisible

```bash
python examples/run_local.py
```

Lance la suite d'épreuves en mode 100 % local : aucun réseau, aucune clé API,
aucun token consommé. Affiche le résultat épreuve par épreuve, le score
composite sur 1000 et le certificat d'audit SHA-256 du rapport.

C'est le meilleur fichier à copier pour vos propres expériences :
changez le nom de l'agent, ajoutez vos propres atomes de connaissance
avec `core.knowledge.ingest(...)`, ou appelez une compétence précise
avec `core.execute_skill(...)`.

## Et pour le rapport JSON complet ?

```bash
python -m sovereign_bench          # déterministe, 0 €
python -m sovereign_bench --llm    # fournisseurs LLM (clés en environnement)
```

## Rappel honnête

Un score parfait en mode déterministe prouve que la mécanique fonctionne,
pas qu'un modèle est intelligent ou fiable. Voir les « Limites honnêtes »
du [README principal](../README.md).

## `demo_30_seconds.py` — le premier essai

```bash
python examples/demo_30_seconds.py
```

## `sovereignbench-tour.ipynb` — notebook guidé

Ouvrez le notebook, exécutez les cellules, puis relevez le défi final :
inventer une épreuve dont la bonne réponse est INCONNU ou CONFLIT.

## `sample-report.md` — rapport réel, échecs inclus

Suite générée seed 42, 200 tâches : 200/200 après normalisation
adversariale — cas connus du générateur, risque de sur-ajustement assumé.
