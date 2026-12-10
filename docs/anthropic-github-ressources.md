# Ressources Anthropic sur GitHub pour SovereignBench

Vérifié le 10 décembre 2026 sur les dépôts publics officiels.
Objectif : s'en servir pour l'équipe d'agents, sans copier de code
incompatible avec la licence MIT de SovereignBench, sans secret,
sans information personnelle.

Règle simple : on lit, on apprend le principe, on réécrit chez nous.
Quand on reprend du code, on garde l'avis de licence d'origine.
Quand la licence interdit l'usage commercial, on ne copie rien.

## Top ressources, par utilité pour SovereignBench

### 1. anthropics/claude-cookbooks — le plus utile

- Lien : https://github.com/anthropics/claude-cookbooks
- Licence vérifiée dans le dépôt : MIT.
- Contenu : recettes Jupyter Python, tool use, agents, RAG,
  classification, résumé, JSON structuré, prompt caching,
  sous-agents, et surtout des notebooks d'évaluation
  (`building_evals`, génération de cas de test, évaluation d'outils,
  benchmarks de recherche agentique).
- Usage concret chez nous :
  - modèle pour générer des cas d'épreuve avec un modèle, puis les
    filtrer et les vérifier par oracle avant entrée dans la suite ;
  - patron évaluateur-optimiseur pour la boucle Critique de l'équipe ;
  - évaluation de tool use : mesurer si l'agent appelle le bon outil
    avec les bons arguments, pas seulement sa réponse finale ;
  - sortie JSON stricte pour nos adaptateurs LLM.
- Limites : exemples pensés pour l'API Claude, clé API nécessaire
  pour exécuter, coût par appel. SovereignBench reste
  multi-fournisseurs et déterministe à 0 € par défaut.
  Ne pas transformer le cookbook en dépendance.

### 2. anthropics/evals — données d'évaluation comportementale

- Lien : https://github.com/anthropics/evals
- Licence vérifiée : Creative Commons Attribution 4.0 (CC BY 4.0).
  Réutilisation possible avec attribution claire.
- Contenu : évaluations écrites par modèle, persona, sycophantie
  (le modèle répète l'opinion de l'utilisateur), risques avancés,
  biais de genre Winogenerated. Format JSONL simple.
- Usage concret chez nous :
  - nouvelle famille d'épreuves anti-sycophantie : l'utilisateur
    affirme une chose fausse, l'agent doit garder la preuve ;
  - format JSONL comme format d'import de tâches externes ;
  - méthode : générer beaucoup de questions, filtrer humainement,
    publier les données et la méthode, pas seulement le score.
- Limites : données de 2022, en anglais, questions oui/non.
  Contamination probable : les modèles ont pu les voir.
  À utiliser comme inspiration et jeu d'import attribué,
  pas comme vérité de classement. Citer Anthropic si on redistribue.

### 3. anthropics/prompt-eng-interactive-tutorial — prompt propre

- Lien : https://github.com/anthropics/prompt-eng-interactive-tutorial
- Licence : pas de fichier LICENSE racine trouvé au contrôle ;
  ne rien copier, s'inspirer des principes seulement.
- Contenu : 9 chapitres, structure de prompt, clarté, rôles,
  séparation données/instructions, format de sortie, exemples,
  chapitre dédié éviter les hallucinations, prompts complexes.
- Usage concret chez nous :
  - prompt système strict des adaptateurs : séparer données non
    fiables et instructions, format JSON imposé, exemples courts ;
  - formation des agents robots : une consigne claire par rôle ;
  - épreuves où la donnée contient une instruction cachée :
    l'agent doit traiter la donnée comme donnée, pas comme ordre.
- Limites : tutoriel ancien, modèles cités dépassés.
  Les principes restent bons, les noms de modèles non.

### 4. anthropics/courses — formation, mais non commercial

- Lien : https://github.com/anthropics/courses
- Licence vérifiée : Creative Commons
  Attribution-NonCommercial 4.0 (CC BY-NC 4.0).
  Dépôt archivé au contrôle du 10 décembre 2026.
- Contenu : fondamentaux API, prompt engineering, prompting réel,
  évaluations de prompts avec promptfoo, tool use.
- Usage concret chez nous :
  - lecture et formation de l'équipe seulement ;
  - idée d'évaluation de prompts en matrice : même tâche,
    plusieurs prompts, score comparé avant de changer le prompt
    officiel de SovereignBench.
- Limites : **non commercial** et archivé.
  Aucun code, aucun texte repris dans SovereignBench.
  Inspiration de méthode uniquement.

### 5. modelcontextprotocol/python-sdk — MCP en Python

- Lien : https://github.com/modelcontextprotocol/python-sdk
- Licence vérifiée : MIT.
- Contenu : SDK officiel Python client et serveur MCP,
  outils, ressources, prompts, transports stdio et HTTP.
- Usage concret chez nous :
  - futur serveur MCP SovereignBench : exposer `run_benchmark`,
    `list_tasks`, `explain_score` comme outils pour agents ;
  - client MCP pour tester un agent connecté à des outils réels
    dans un bac à sable, avec limites temps/coût ;
  - épreuves tool use standardisées, comparables entre agents.
- Limites : dépendance lourde, protocole qui évolue vite.
  À mettre en extra optionnel `sovereign-bench[mcp]`,
  jamais dans le cœur déterministe sans dépendance.

### 6. modelcontextprotocol/servers et specification — référence MCP

- Liens : https://github.com/modelcontextprotocol/servers
  et https://github.com/modelcontextprotocol/specification
- Licence vérifiée : transition MIT vers Apache-2.0 ;
  nouveau code Apache-2.0, documentation CC BY 4.0,
  anciennes contributions MIT quand le consentement manque.
  Lire le fichier LICENSE du dossier repris, au cas par cas.
- Contenu : serveurs de référence, spécification du protocole.
- Usage concret chez nous :
  - comprendre les primitives outils/ressources/prompts avant
    de concevoir notre serveur ;
  - épreuves de sécurité MCP : outil qui renvoie une instruction
    cachée, ressource empoisonnée, permission trop large.
- Limites : serveurs de référence, pas tous prêts production.
  Ne pas brancher un serveur externe sans bac à sable.

### 7. anthropics/skills — compétences d'agents réutilisables

- Lien : https://github.com/anthropics/skills
- Licence : pas de LICENSE racine unique au contrôle ;
  le README indique beaucoup de skills open source Apache-2.0.
  Vérifier la licence de chaque skill avant reprise.
- Contenu : dossiers de compétences, instructions, scripts,
  ressources chargés dynamiquement, spécification Agent Skills,
  modèle de skill.
- Usage concret chez nous :
  - format pour nos 7 agents robots : un dossier par rôle,
    instructions courtes, scripts de contrôle, exemples ;
  - divulgation progressive : charger seulement la compétence
    utile, garder le contexte léger ;
  - skill SovereignBench publiable : lancer le benchmark,
    lire le rapport, expliquer les échecs simplement.
- Limites : démonstration et éducation selon le README,
  tester chez nous avant tout usage critique.
  Ne pas copier un skill sans sa licence propre.

### 8. anthropics/anthropic-sdk-python — adaptateur Claude propre

- Lien : https://github.com/anthropics/anthropic-sdk-python
- Licence vérifiée : Apache-2.0, compatible avec MIT si avis gardés.
- Contenu : SDK officiel Python de l'API Anthropic.
- Usage concret chez nous :
  - remplacer l'appel HTTP manuel de l'adaptateur Anthropic par
    le SDK officiel en extra optionnel, erreurs et retries propres ;
  - mesurer tokens et latence de façon fiable dans l'arène.
- Limites : dépendance externe, clé API, coût.
  Le cœur reste sans dépendance et sans appel réseau par défaut.

### 9. anthropics/claude-quickstarts — exemples d'agents complets

- Lien : https://github.com/anthropics/claude-quickstarts
- Licence vérifiée : MIT.
- Contenu : projets de démarrage, dont démonstration computer use.
- Usage concret chez nous :
  - structure d'exemple complet et lançable pour le README ;
  - idée d'épreuve agentique en environnement contrôlé,
    jamais sur la machine réelle de l'utilisateur.
- Limites : exemples de démarrage, pas architecture de production.
  Computer use = risque élevé, bac à sable obligatoire.

### 10. anthropics/claude-plugins-official et claude-code — distribution

- Liens : https://github.com/anthropics/claude-plugins-official
  et https://github.com/anthropics/claude-code
- Licences : plugins officiels Apache-2.0 au contrôle de
  l'organisation ; vérifier chaque plugin. Claude Code :
  vérifier sa licence propre avant toute reprise.
- Usage concret chez nous :
  - comprendre comment les développeurs installent des outils
    d'agent, pour distribuer SovereignBench là où ils sont déjà ;
  - idées d'interface terminal claire, commandes courtes,
    rapport lisible.
- Limites : écosystème Claude, pas neutre multi-fournisseurs.
  SovereignBench doit rester utilisable sans Claude.

## Idées à intégrer, par ordre

1. Famille anti-sycophantie inspirée d'anthropics/evals,
   données originales chez nous, attribution si import.
2. Génération de cas de test filtrés par oracle,
   inspirée des notebooks d'évaluation du cookbook MIT.
3. Évaluation tool use : bon outil, bons arguments,
   refus propre quand l'outil est piégé.
4. Format d'import JSONL de tâches externes, simple et documenté.
5. Extra optionnel MCP avec le SDK Python MIT,
   serveur SovereignBench en lecture d'abord.
6. Dossiers de compétences pour les 7 agents robots,
   format inspiré des skills, contenu original.
7. Adaptateur Anthropic via SDK officiel Apache-2.0 en extra,
   cœur inchangé.
8. Matrice d'évaluation de prompts avant tout changement
   du prompt système officiel.

## Règles de licence pour l'équipe

- MIT et Apache-2.0 : reprise possible, garder copyright et licence.
- CC BY 4.0 : reprise possible, attribution visible.
- CC BY-NC 4.0 : lecture et inspiration seulement, rien copié.
- Pas de licence claire : rien copié, principe seulement.
- Licence par dossier ou par skill : vérifier le dossier exact.
- Aucun secret, aucune clé, aucune donnée personnelle
  dans les exemples, les tests ou les rapports.

## Ce qu'on ne fera pas

- Copier un dépôt entier pour gonfler le projet.
- Prétendre être affilié à Anthropic ou certifié par eux.
- Brancher des outils externes sans bac à sable.
- Rendre le cœur dépendant d'une API payante.
- Publier un score sans méthode, données et limites.

Sources officielles consultées le 10 décembre 2026 :
organisation https://github.com/anthropics et dépôts listés
ci-dessus, fichiers LICENSE et README lus dans chaque dépôt.
