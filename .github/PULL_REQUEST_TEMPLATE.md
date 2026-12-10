## Quoi ?

<!-- Résumez le changement en 2-3 phrases. Liez l'issue concernée : Closes #123 -->

## Pourquoi ?

<!-- Le problème résolu ou le plaisir ajouté : nouvelle épreuve, attaque
     bloquée, documentation plus claire… -->

## Comment c'est testé

- [ ] `python -m unittest discover -s tests -v` passe en local
- [ ] Nouveaux tests ajoutés (pour une épreuve ou un correctif)
- [ ] `python -m sovereign_bench` fonctionne toujours sans réseau ni clé

## Ce que ça ne prouve pas

<!-- Soyez honnête, c'est le thème du projet : limites du changement,
     cas non couverts, score non comparable, etc. -->

## Vérifications

- [ ] Aucun secret, clé API ni information personnelle dans le code,
      les tests ou les exemples (données fictives uniquement)
- [ ] Le mode par défaut reste 100 % local, sans appel réseau
- [ ] Bibliothèque standard uniquement (ou discussion préalable en issue)
- [ ] Documentation mise à jour si le comportement change
