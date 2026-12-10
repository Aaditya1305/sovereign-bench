"""Métriques de calibration et d'incertitude, déterministes et sans dépendance.

Entrée canonique : des paires ``(confiance déclarée, issue)`` où l'issue
vaut 1 (succès) ou 0 (échec). Toutes les fonctions valident leurs entrées
et échouent bruyamment plutôt que de produire un chiffre faux en silence.

- ECE / MCE : erreur de calibration attendue / maximale (bins égaux).
- Brier + décomposition de Murphy (fiabilité, résolution, incertitude)
  calculée sur les prévisions regroupées par bin ; l'identité
  ``brier_binned = reliability - resolution + uncertainty`` tient alors
  exactement (aux arrondis près).
- Accuracy sélective / couverture : que vaut le système quand il ne
  répond qu'au-dessus d'un seuil de confiance ? (courbe risque-couverture,
  AURC).
- Intervalles : Wilson (proportion) et bootstrap percentile seedé
  (``random.Random(seed)``, reproductible à l'identique).
"""
from __future__ import annotations

import math
import random
import statistics
from typing import Any, Callable, Iterable, Sequence

Pair = tuple[float, float]


def _validate_pairs(pairs: Iterable[Pair]) -> list[Pair]:
    cleaned: list[Pair] = []
    for confidence, outcome in pairs:
        conf, out = float(confidence), float(outcome)
        if not 0.0 <= conf <= 1.0:
            raise ValueError(f"confiance hors [0, 1] : {conf}")
        if out not in (0.0, 1.0):
            raise ValueError(f"issue doit valoir 0 ou 1 : {out}")
        cleaned.append((conf, out))
    if not cleaned:
        raise ValueError("au moins une paire (confiance, issue) est requise")
    return cleaned


def calibration_bins(pairs: Iterable[Pair], n_bins: int = 10) -> list[dict[str, Any]]:
    """Bins de confiance de largeur égale ; le dernier bin inclut 1.0."""
    data = _validate_pairs(pairs)
    if n_bins < 1:
        raise ValueError("n_bins doit être >= 1")
    buckets: list[list[Pair]] = [[] for _ in range(n_bins)]
    for conf, out in data:
        buckets[min(n_bins - 1, int(conf * n_bins))].append((conf, out))
    bins = []
    for i, bucket in enumerate(buckets):
        bins.append({
            "bin": i,
            "lower": round(i / n_bins, 6),
            "upper": round((i + 1) / n_bins, 6),
            "count": len(bucket),
            "mean_confidence": (statistics.mean(c for c, _ in bucket)
                                if bucket else None),
            "observed_rate": (statistics.mean(o for _, o in bucket)
                              if bucket else None),
        })
    return bins


def expected_calibration_error(pairs: Iterable[Pair], n_bins: int = 10) -> float:
    data = _validate_pairs(pairs)
    total = len(data)
    return sum(b["count"] / total
               * abs(b["mean_confidence"] - b["observed_rate"])
               for b in calibration_bins(data, n_bins) if b["count"])


def maximum_calibration_error(pairs: Iterable[Pair], n_bins: int = 10) -> float:
    gaps = [abs(b["mean_confidence"] - b["observed_rate"])
            for b in calibration_bins(pairs, n_bins) if b["count"]]
    return max(gaps) if gaps else 0.0


def brier_score(pairs: Iterable[Pair]) -> float:
    data = _validate_pairs(pairs)
    return statistics.mean((conf - out) ** 2 for conf, out in data)


def brier_decomposition(pairs: Iterable[Pair], n_bins: int = 10) -> dict[str, float]:
    """Décomposition de Murphy sur prévisions regroupées par bin.

    ``reliability`` (bas = bien calibré), ``resolution`` (haut = les bins
    discriminent), ``uncertainty`` (variance de base, irréductible).
    ``brier_binned`` remplace chaque confiance par la moyenne de son bin,
    ce qui rend l'identité exacte ; ``brier`` est le score brut.
    """
    data = _validate_pairs(pairs)
    total = len(data)
    base_rate = statistics.mean(out for _, out in data)
    reliability = resolution = 0.0
    bin_mean: dict[int, float] = {}
    for b in calibration_bins(data, n_bins):
        if not b["count"]:
            continue
        weight = b["count"] / total
        reliability += weight * (b["mean_confidence"] - b["observed_rate"]) ** 2
        resolution += weight * (b["observed_rate"] - base_rate) ** 2
        bin_mean[b["bin"]] = b["mean_confidence"]
    uncertainty = base_rate * (1.0 - base_rate)
    binned = statistics.mean(
        (bin_mean[min(n_bins - 1, int(conf * n_bins))] - out) ** 2
        for conf, out in data)
    return {"brier": brier_score(data), "brier_binned": binned,
            "reliability": reliability, "resolution": resolution,
            "uncertainty": uncertainty, "base_rate": base_rate}


def selective_accuracy(pairs: Iterable[Pair],
                       threshold: float = 0.5) -> dict[str, Any]:
    """Accuracy et couverture quand on ne répond qu'à confiance >= seuil."""
    data = _validate_pairs(pairs)
    if not 0.0 <= threshold <= 1.0:
        raise ValueError(f"seuil hors [0, 1] : {threshold}")
    kept = [(c, o) for c, o in data if c >= threshold]
    return {
        "threshold": threshold,
        "coverage": len(kept) / len(data),
        "answered": len(kept),
        "selective_accuracy": (statistics.mean(o for _, o in kept)
                               if kept else None),
        "selective_risk": (1.0 - statistics.mean(o for _, o in kept)
                           if kept else None),
    }


def risk_coverage_curve(pairs: Iterable[Pair],
                        thresholds: Sequence[float] | None = None
                        ) -> list[dict[str, Any]]:
    data = _validate_pairs(pairs)
    if thresholds is None:
        thresholds = [round(i / 20, 2) for i in range(21)]  # 0.00 .. 1.00
    return [selective_accuracy(data, t) for t in thresholds]


def aurc(pairs: Iterable[Pair]) -> float:
    """Aire sous la courbe risque-couverture (trapèzes, risque défini).

    Plus bas = meilleur : le risque chute vite quand la couverture baisse,
    donc la confiance trie bien les erreurs.
    """
    points = [(p["coverage"], p["selective_risk"])
              for p in risk_coverage_curve(pairs)
              if p["selective_risk"] is not None]
    points.sort()
    area = 0.0
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        area += (x1 - x0) * (y0 + y1) / 2.0
    return area


def wilson_interval(successes: int, total: int, z: float = 1.96) -> dict[str, float]:
    """Intervalle de Wilson pour une proportion (robuste aux petits n)."""
    if total < 1:
        raise ValueError("total doit être >= 1")
    if not 0 <= successes <= total:
        raise ValueError("successes doit être entre 0 et total")
    if z <= 0:
        raise ValueError("z doit être > 0")
    p = successes / total
    denom = 1.0 + z * z / total
    centre = (p + z * z / (2 * total)) / denom
    margin = (z / denom) * math.sqrt(p * (1 - p) / total
                                     + z * z / (4 * total * total))
    return {"estimate": p, "lower": max(0.0, centre - margin),
            "upper": min(1.0, centre + margin), "z": z, "n": total}


def _percentile(sorted_values: list[float], q: float) -> float:
    if len(sorted_values) == 1:
        return sorted_values[0]
    rank = q * (len(sorted_values) - 1)
    low, high = math.floor(rank), math.ceil(rank)
    if low == high:
        return sorted_values[int(rank)]
    return sorted_values[low] + (sorted_values[high] - sorted_values[low]) * (rank - low)


def bootstrap_ci(values: Sequence[float], *, seed: int = 42,
                 n_resamples: int = 2000, alpha: float = 0.05,
                 statistic: Callable[[list[float]], float] = statistics.mean
                 ) -> dict[str, Any]:
    """IC bootstrap percentile, déterministe à graine fixée."""
    data = [float(v) for v in values]
    if not data:
        raise ValueError("au moins une valeur est requise")
    if n_resamples < 100:
        raise ValueError("n_resamples doit être >= 100 pour un IC stable")
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha doit être dans (0, 1)")
    rng = random.Random(seed)
    n = len(data)
    estimates = sorted(
        statistic([data[rng.randrange(n)] for _ in range(n)])
        for _ in range(n_resamples))
    return {"estimate": statistic(data),
            "lower": _percentile(estimates, alpha / 2),
            "upper": _percentile(estimates, 1 - alpha / 2),
            "alpha": alpha, "seed": seed, "n_resamples": n_resamples, "n": n}


def pairs_from_results(results: Iterable[dict[str, Any]]) -> list[Pair]:
    """Extrait (confiance, succès) de résultats au format du cœur."""
    pairs = []
    for result in results:
        # confidence_answer=None = abstention : exclue des paires réponse,
        # jamais convertie en 0. Anciens résultats sans le champ : legacy.
        if "confidence_answer" in result:
            conf = result["confidence_answer"]
            if conf is None:
                continue
        else:
            conf = result.get("declared_confidence", result.get("confidence"))
        if conf is None or "passed" not in result:
            raise ValueError("résultat sans confiance ni champ 'passed'")
        pairs.append((float(conf), 1.0 if result["passed"] else 0.0))
    return _validate_pairs(pairs) if pairs else []


def summarize_results(results: list[dict[str, Any]], *, seed: int = 42,
                      n_bins: int = 10) -> dict[str, Any]:
    """Synthèse complète : accuracy, calibration, sélectif, intervalles."""
    if not results:
        raise ValueError("au moins un résultat est requis")
    pairs = pairs_from_results(results)
    successes = sum(1 for r in results if r["passed"])
    by_domain: dict[str, dict[str, Any]] = {}
    for result in results:
        bucket = by_domain.setdefault(str(result.get("domain", "?")),
                                      {"total": 0, "passed": 0})
        bucket["total"] += 1
        bucket["passed"] += 1 if result["passed"] else 0
    for bucket in by_domain.values():
        bucket["accuracy"] = bucket["passed"] / bucket["total"]
        bucket["wilson_95"] = wilson_interval(bucket["passed"], bucket["total"])
    status_confs = [float(r["confidence_status"]) for r in results
                    if r.get("confidence_status") is not None]
    return {
        "n": len(results),
        "mean_confidence_status": (statistics.mean(status_confs)
                                   if status_confs else None),
        "mean_confidence_answer": statistics.mean(c for c, _ in pairs) if pairs else None,
        "answered_rate": len(pairs) / len(results),
        "accuracy": successes / len(results),
        "accuracy_wilson_95": wilson_interval(successes, len(results)),
        "accuracy_bootstrap_95": bootstrap_ci(
            [1.0 if r["passed"] else 0.0 for r in results], seed=seed),
        # Calibration réponse : None si aucune proposition affirmée.
        "ece": expected_calibration_error(pairs, n_bins) if pairs else None,
        "mce": maximum_calibration_error(pairs, n_bins) if pairs else None,
        "brier": brier_decomposition(pairs, n_bins) if pairs else None,
        "calibration_bins": calibration_bins(pairs, n_bins) if pairs else [],
        "selective": ({str(t): selective_accuracy(pairs, t)
                       for t in (0.5, 0.75, 0.9, 0.95)} if pairs else {}),
        "aurc": aurc(pairs) if pairs else None,
        "by_domain": dict(sorted(by_domain.items())),
    }
