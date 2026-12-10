# Feuille de route

SovereignBench existe d'abord pour le plaisir : un petit benchmark
épistémique qu'on lance en 30 secondes, qu'on casse, qu'on améliore.
Cette feuille de route donne une direction, pas des engagements : aucun
délai n'est promis, et l'ordre peut changer selon l'envie et les
contributions.

## Maintenant — le terrain de jeu

- [x] Suite d'épreuves déterministes (8 compétences), score composite /1000, certificat SHA-256
- [x] Mode local 0 €, 0 réseau, 0 dépendance (bibliothèque standard)
- [x] Mode LLM optionnel multi-fournisseurs avec repli déterministe
- [x] Tests unitaires et CI Python 3.11 / 3.12 / 3.13
- [x] Documentation FR/EN, exemples, modèles d'issue et de PR

## Ensuite — plus de jeu, plus d'honnêteté

- [ ] Nouvelles épreuves proposées par la communauté, surtout des cas
      « INCONNU » et « CONFLIT » plus retors
- [ ] Banque d'attaques d'injection de prompt, alimentée par les
      contournements trouvés par les contributeurs
- [ ] Variantes paramétrables des épreuves (graines, valeurs tirées) pour
      limiter l'apprentissage par cœur des réponses publiques
- [ ] Rapport lisible en terminal et export HTML simple, toujours sans
      dépendance
- [ ] Arène locale : comparer plusieurs modèles (dont Ollama) côte à côte
      sur la même suite, avec le même certificat d'audit
- [ ] Documentation des pondérations du score et discussion ouverte sur
      leur pertinence

## Plus tard — si l'envie et la communauté suivent

- [ ] Paquet installable (`pip install`) si le projet grandit assez
- [ ] Épreuves par domaine (santé, droit, finance…) avec données
      entièrement fictives
- [ ] Classement communautaire opt-in, avec rapports signés et
      reproductibles — en gardant en tête qu'un score sur des épreuves
      publiques ne certifie rien

## Monétisation possible, plus tard, sans promesse

Si un jour le projet intéresse du monde au-delà du cercle des curieux,
plusieurs pistes pourraient être explorées. **Rien n'est décidé, rien
n'est promis** — ni revenu, ni délai, ni même que ça arrive :

- **Sponsoring** : soutien volontaire de particuliers ou d'entreprises
  qui utilisent le projet, sans contrepartie de score.
- **Audits** : appliquer la méthode (statuts épistémiques, calibration,
  anti-hallucination) à l'agent ou au produit d'un client, en prestation.
- **Formation** : ateliers sur l'évaluation honnête des agents IA,
  en s'appuyant sur le benchmark comme support pédagogique.
- **Hébergement d'arène** : version hébergée de l'arène de comparaison
  de modèles, le code du benchmark restant libre.

Garde-fous si ce jour vient : le cœur du benchmark reste open source sous
licence MIT, aucun score ne s'achète, et les limites honnêtes du README
restent affichées en premier. Le plaisir et la confiance d'abord ;
l'argent, seulement s'il suit naturellement.

## Hors périmètre

- Devenir une certification officielle ou un classement de référence.
- Remplacer une vraie protection anti-injection en production.
- Collecter des données personnelles ou des clés API des utilisateurs.
