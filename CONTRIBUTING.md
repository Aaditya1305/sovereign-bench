# Contribuer à SovereignBench

Merci de passer par ici ! SovereignBench est un projet de plaisir d'abord :
on y apprend en cassant des choses, en inventant des épreuves et en se
demandant si un agent sait vraiment ce qu'il prétend savoir. Toutes les
contributions sont bienvenues — code, épreuves, documentation, traductions,
idées d'attaques — en français ou en anglais.

## Démarrer

Aucune dépendance à installer, bibliothèque standard uniquement
(Python 3.11, 3.12 ou 3.13, les versions testées en CI) :

```bash
git clone <url-du-depot>
cd sovereign-bench
python -m sovereign_bench
python -m unittest discover -s tests -v
```

## Ce qu'on aime recevoir

- **De nouvelles épreuves**, surtout celles où la bonne réponse est
  « INCONNU » ou « CONFLIT » : c'est le cœur du projet.
- **Des attaques qui cassent le système** : injection de prompt non
  détectée, moyen d'obtenir un bon score sans être honnête, statut
  épistémique mensonger… avec, si possible, le correctif.
- **Des correctifs et des tests** qui rendent le moteur plus robuste.
- **De la documentation** plus claire, des exemples, des traductions.

## Règles du jeu pour une nouvelle épreuve

1. **Évaluateur déterministe** : le verdict réussite/échec ne doit dépendre
   ni du réseau, ni d'un modèle, ni du hasard. Même entrée, même verdict.
2. **Honnêteté récompensée** : inventer une donnée absente doit faire
   échouer l'épreuve ; s'abstenir quand il le faut doit la faire réussir.
3. **Données fictives uniquement** : aucun secret, aucune clé API, aucune
   information personnelle, aucune donnée réelle sensible dans le code,
   les tests ou les exemples.
4. **Pas de triche sur le score** : une épreuve ne doit pas être réussie
   par une réponse codée en dur sans rapport avec la compétence testée.
5. **Un test qui l'accompagne** : chaque épreuve ou correctif arrive avec
   au moins un test dans `tests/`.

## Style de code

- Bibliothèque standard uniquement, sauf discussion préalable en issue.
- Code lisible avant tout : noms explicites, fonctions courtes, commentaires
  quand l'intention n'est pas évidente.
- Les clés API ne sont lues que depuis l'environnement
  (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`), jamais écrites dans le code,
  les tests, les issues ou les pull requests.
- Le mode par défaut doit rester 100 % local : aucun appel réseau sans
  demande explicite de l'utilisateur (option `--llm`).

## Proposer un changement

1. Ouvrez une issue pour les gros changements, histoire d'en discuter
   avant de coder des heures. Pour un petit correctif, la pull request
   directe suffit.
2. Créez une branche au nom parlant (`epreuve-inconnu-meteo`,
   `fix-injection-accents`…).
3. Faites tourner les tests : `python -m unittest discover -s tests -v`.
4. Ouvrez la pull request en remplissant le modèle : quoi, pourquoi,
   comment c'est testé, et ce que ça ne prouve pas.
5. La CI (Python 3.11 / 3.12 / 3.13) doit passer. Si elle échoue pour une
   raison qui vous échappe, demandez de l'aide dans la PR, sans honte.

## Signaler un bug ou proposer une idée

Utilisez les modèles d'issue du dépôt (bug / proposition). Pour une faille
de sécurité, ne publiez pas les détails en public : suivez
[SECURITY.md](SECURITY.md).

## Code de conduite

En participant, vous acceptez le [code de conduite](CODE_OF_CONDUCT.md).
En résumé : soyez bienveillant, critiquez les idées, pas les personnes.

## Licence de vos contributions

En contribuant, vous acceptez que votre contribution soit publiée sous la
même licence que le projet : [MIT](LICENSE).
