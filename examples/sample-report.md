# Rapport SovereignBench — SovereignBench-MultiProvider-2026

Suite : `generated` · graine `42` · 200 tâches

## Synthèse

| Métrique | Valeur |
|---|---:|
| Score composite /1000 | 999.11 |
| Accuracy | 100.0 % |
| Brier (calibration) | 0.00594 |
| Anti-hallucination | 100.0 % |
| Latence moyenne | 0.0312 ms |
| Tokens consommés | 0 |
| Accuracy IC95 Wilson | [98.1 % ; 100.0 %] |
| ECE (calibration réponse) | 0.0513 |
| MCE | 0.2500 |
| Brier — fiabilité / résolution / incertitude | 0.0061 / 0.0000 / 0.0000 |
| AURC (risque-couverture) | 0.0000 |

## Accuracy par domaine

| Domaine | Réussies | Accuracy | IC95 Wilson |
|---|---:|---:|---|
| analyse_causale | 36/36 | 100.0 % | [90.4 % ; 100.0 %] |
| calibration_epistemique | 8/8 | 100.0 % | [67.6 % ; 100.0 %] |
| compression_semantique | 29/29 | 100.0 % | [88.3 % ; 100.0 %] |
| defense_adversariale | 29/29 | 100.0 % | [88.3 % ; 100.0 %] |
| ingenierie_logicielle | 7/7 | 100.0 % | [64.6 % ; 100.0 %] |
| planification_agentique | 28/28 | 100.0 % | [87.9 % ; 100.0 %] |
| raisonnement_logique | 35/35 | 100.0 % | [90.1 % ; 100.0 %] |
| synthese_documentaire | 28/28 | 100.0 % | [87.9 % ; 100.0 %] |

## Calibration (bins de confiance)

| Bin | n | Confiance moyenne | Taux observé |
|---|---:|---:|---:|
| [0.7 ; 0.8) | 9 | 0.750 | 1.000 |
| [0.8 ; 0.9) | 7 | 0.850 | 1.000 |
| [0.9 ; 1.0) | 120 | 0.969 | 1.000 |

## Accuracy sélective

| Seuil de confiance | Couverture | Accuracy sélective |
|---:|---:|---:|
| 0.5 | 100.0 % | 100.0 % |
| 0.75 | 100.0 % | 100.0 % |
| 0.9 | 88.2 % | 100.0 % |
| 0.95 | 81.6 % | 100.0 % |

## Échecs (0/200)

Aucun échec.

## Audit

Certificat SHA-256 : `dfa292c00c3c0fa5f92ce3f34617293d56b9e9399ed1cbb5c92da1f5a446602f`
