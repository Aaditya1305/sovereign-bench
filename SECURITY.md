# Politique de sécurité

SovereignBench est un projet de loisir en bibliothèque standard Python.
Son mode par défaut ne fait aucun appel réseau et ne manipule aucun secret.
Le mode `--llm` lit les clés API uniquement depuis l'environnement
(`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`) au moment de l'appel.

## Signaler une vulnérabilité

Merci de **ne pas publier les détails d'une faille dans une issue
publique**. À la place :

1. Si le signalement privé de vulnérabilités (« private vulnerability
   reporting ») est activé sur le dépôt GitHub, utilisez-le : c'est le
   canal préféré.
2. Sinon, ouvrez une issue courte et factuelle (« possible problème de
   sécurité dans tel fichier, je demande un canal privé ») sans code
   d'exploitation, sans secret et sans donnée personnelle, et attendez
   qu'un mainteneur vous indique comment transmettre les détails.

Aucun délai de réponse ou de correction n'est garanti : le projet est tenu
sur du temps libre, sans équipe de sécurité dédiée. Aucune récompense
(bug bounty) n'est offerte.

## Périmètre

Sont particulièrement bienvenus les signalements concernant :

- une fuite possible de clé API (journal, rapport JSON, message d'erreur) ;
- un contournement de la défense anti-injection qui mènerait à exfiltrer
  une donnée plutôt qu'à simplement réussir une épreuve ;
- une exécution de code ou un accès fichier/réseau non prévu en mode local ;
- un moyen de falsifier le rapport ou son certificat SHA-256 sans que ce
  soit détectable.

Les contournements « sportifs » des épreuves (obtenir un bon score sans
être honnête) ne sont pas des failles de sécurité : ce sont des bugs du
benchmark, à signaler en issue publique avec le sourire — voir
[CONTRIBUTING.md](CONTRIBUTING.md).

## Versions prises en charge

Seule la dernière version publiée (branche principale) reçoit des
correctifs. Les anciennes versions ne sont pas maintenues.

## Bonnes pratiques pour les utilisateurs

- Ne commitez jamais vos clés API ; passez-les par l'environnement.
- Ne collez jamais une clé, un secret ou une donnée personnelle dans une
  issue, une pull request ou un rapport de benchmark partagé.
- Traitez les réponses des modèles distants comme des données non fiables :
  la défense anti-injection du projet repose sur des motifs connus et ne
  remplace pas une vraie protection en production.
