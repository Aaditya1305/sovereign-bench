# Changelog

## 0.1.0 — équipe robots (inclus dans la première version publique)

- Défense adversariale normalisée : leet, lettres espacées, zéro-largeur,
  homoglyphes et accents repliés avant détection ; motifs étroits pour
  éviter les faux positifs bénins. Suite seed 42 : 200/200, cas connus.
- Confiances séparées `confidence_status` / `confidence_answer` ;
  Brier/ECE sur la réponse, ancien champ `confidence` compatible.
- Tests : 36/36.
- CI GitHub Actions verte : Python 3.11, 3.12 et 3.13, 36 tests unitaires.

### Base 0.1.0

- Suite cœur de 19 épreuves déterministes sur 8 compétences épistémiques.
- Générateurs seedés de grandes suites paramétriques avec oracle.
- Métriques de calibration, couverture sélective et intervalles.
- Rapports Markdown et HTML autonome sans CDN.
- Registre de plugins de tâches avec validation.
- Documentation française et anglaise, recherche sur les benchmarks
  existants, frontières épistémiques, architecture et guide d'auteur.
- CI GitHub Actions Python 3.11, 3.12 et 3.13.

Limites : passe-temps et banc d'essai, pas une certification. Épreuves
publiques, défense anti-injection par motifs, adaptateurs LLM non vérifiés
contre les vraies API dans ce dépôt.
