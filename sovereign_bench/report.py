"""Rapports Markdown et HTML autonome (aucun CDN, aucun asset externe).

Le HTML embarque son CSS et ses graphiques en barres SVG inline : il
s'ouvre hors ligne, s'archive tel quel et ne fuit aucune requête réseau.
Tout contenu issu du rapport est échappé (HTML comme Markdown) : un titre
de tâche contenant ``<script>`` ou ``|`` ne casse ni la page ni le tableau.
Le rendu est déterministe : aucun horodatage n'est inventé, seuls les
champs présents dans le rapport sont affichés.
"""
from __future__ import annotations

import html
from pathlib import Path
from typing import Any

from .metrics import summarize_results


def _advanced(report: dict[str, Any]) -> dict[str, Any] | None:
    if isinstance(report.get("advanced_metrics"), dict):
        return report["advanced_metrics"]
    results = report.get("results") or []
    if results and all("passed" in r for r in results):
        try:
            return summarize_results(results)
        except ValueError:
            return None
    return None


def _pct(value: float | None) -> str:
    return "—" if value is None else f"{value * 100:.1f} %"


def _md_cell(value: Any) -> str:
    return str(value).replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ")


def render_markdown(report: dict[str, Any]) -> str:
    metrics = report.get("metrics", {})
    advanced = _advanced(report)
    results = report.get("results", [])
    lines = [f"# Rapport SovereignBench — {_md_cell(report.get('agent_name', '?'))}",
             ""]
    if "suite" in report:
        lines += [f"Suite : `{_md_cell(report['suite'])}`"
                  + (f" · graine `{report['seed']}`" if "seed" in report else "")
                  + f" · {len(results)} tâches", ""]
    lines += ["## Synthèse", "",
              "| Métrique | Valeur |", "|---|---:|"]
    rows = [
        ("Score composite /1000", metrics.get("composite_score_1000", "—")),
        ("Accuracy", f"{metrics.get('accuracy_pct', '—')} %"),
        ("Brier (calibration)", metrics.get("brier_calibration_score", "—")),
        ("Anti-hallucination", f"{metrics.get('anti_hallucination_index_pct', '—')} %"),
        ("Latence moyenne", f"{metrics.get('mean_latency_ms', '—')} ms"),
        ("Tokens consommés", metrics.get("total_tokens_consumed", "—")),
    ]
    if advanced:
        wilson = advanced["accuracy_wilson_95"]
        rows += [
            ("Accuracy IC95 Wilson",
             f"[{_pct(wilson['lower'])} ; {_pct(wilson['upper'])}]"),
            ("ECE (calibration réponse)",
             f"{advanced['ece']:.4f}" if advanced.get('ece') is not None else "n/a (aucune réponse affirmée)"),
            ("MCE", f"{advanced['mce']:.4f}"),
            ("Brier — fiabilité / résolution / incertitude",
             f"{advanced['brier']['reliability']:.4f} / "
             f"{advanced['brier']['resolution']:.4f} / "
             f"{advanced['brier']['uncertainty']:.4f}"),
            ("AURC (risque-couverture)", f"{advanced['aurc']:.4f}"),
        ]
    lines += [f"| {name} | {_md_cell(value)} |" for name, value in rows]
    if advanced:
        lines += ["", "## Accuracy par domaine", "",
                  "| Domaine | Réussies | Accuracy | IC95 Wilson |",
                  "|---|---:|---:|---|"]
        for domain, bucket in advanced["by_domain"].items():
            w = bucket["wilson_95"]
            lines.append(
                f"| {_md_cell(domain)} | {bucket['passed']}/{bucket['total']} "
                f"| {_pct(bucket['accuracy'])} "
                f"| [{_pct(w['lower'])} ; {_pct(w['upper'])}] |")
        lines += ["", "## Calibration (bins de confiance)", "",
                  "| Bin | n | Confiance moyenne | Taux observé |",
                  "|---|---:|---:|---:|"]
        for b in advanced["calibration_bins"]:
            if b["count"]:
                lines.append(
                    f"| [{b['lower']:.1f} ; {b['upper']:.1f}) | {b['count']} "
                    f"| {b['mean_confidence']:.3f} | {b['observed_rate']:.3f} |")
        lines += ["", "## Accuracy sélective", "",
                  "| Seuil de confiance | Couverture | Accuracy sélective |",
                  "|---:|---:|---:|"]
        for threshold, sel in advanced["selective"].items():
            lines.append(f"| {threshold} | {_pct(sel['coverage'])} "
                         f"| {_pct(sel['selective_accuracy'])} |")
    failures = [r for r in results if not r.get("passed")]
    lines += ["", f"## Échecs ({len(failures)}/{len(results)})", ""]
    if failures:
        lines += ["| Tâche | Domaine | Confiance | Statut | Réponse |",
                  "|---|---|---:|---|---|"]
        for r in failures:
            lines.append(
                f"| {_md_cell(r.get('task_id', '?'))} — {_md_cell(r.get('title', ''))} "
                f"| {_md_cell(r.get('domain', ''))} "
                f"| {float(r.get('declared_confidence', 0)):.2f} "
                f"| {_md_cell(r.get('epistemic_status', ''))} "
                f"| {_md_cell(str(r.get('output_summary', ''))[:80])} |")
    else:
        lines.append("Aucun échec.")
    if report.get("audit_certificate_sha256"):
        lines += ["", "## Audit", "",
                  f"Certificat SHA-256 : `{report['audit_certificate_sha256']}`"]
    return "\n".join(lines) + "\n"


def _svg_bars(items: list[tuple[str, float]], *, width: int = 680,
              bar_height: int = 22, gap: int = 8) -> str:
    """Barres horizontales SVG inline, valeurs dans [0, 1]."""
    if not items:
        return ""
    label_w, value_w = 210, 64
    plot_w = width - label_w - value_w
    height = len(items) * (bar_height + gap) + gap
    parts = [f'<svg width="{width}" height="{height}" '
             f'viewBox="0 0 {width} {height}" role="img" '
             f'aria-label="Graphique en barres">']
    for i, (label, value) in enumerate(items):
        clamped = max(0.0, min(1.0, value))
        y = gap + i * (bar_height + gap)
        parts.append(
            f'<text x="0" y="{y + bar_height - 6}" class="lbl">'
            f'{html.escape(label)}</text>'
            f'<rect x="{label_w}" y="{y}" width="{plot_w}" '
            f'height="{bar_height}" class="track"/>'
            f'<rect x="{label_w}" y="{y}" width="{plot_w * clamped:.1f}" '
            f'height="{bar_height}" class="bar"/>'
            f'<text x="{label_w + plot_w + 8}" y="{y + bar_height - 6}" '
            f'class="val">{clamped * 100:.1f} %</text>')
    parts.append("</svg>")
    return "".join(parts)


_CSS = """
:root{color-scheme:light dark}
body{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;margin:2rem auto;
max-width:820px;padding:0 1rem;line-height:1.5}
table{border-collapse:collapse;width:100%;margin:1rem 0}
th,td{border:1px solid #8884;padding:.4rem .6rem;text-align:left}
th{background:#8882}td.num,th.num{text-align:right}
.bar{fill:#2f7d4f}.track{fill:#8883}
.lbl,.val{font-size:13px;fill:currentColor}
code{word-break:break-all}.fail{color:#b3261e}
"""


def render_html(report: dict[str, Any]) -> str:
    metrics = report.get("metrics", {})
    advanced = _advanced(report)
    results = report.get("results", [])
    esc = html.escape
    parts = ["<!DOCTYPE html>", '<html lang="fr"><head><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width, initial-scale=1">',
             f"<title>SovereignBench — {esc(str(report.get('agent_name', '?')))}</title>",
             f"<style>{_CSS}</style></head><body>",
             f"<h1>Rapport SovereignBench — {esc(str(report.get('agent_name', '?')))}</h1>"]
    if "suite" in report:
        seed = f" · graine {esc(str(report['seed']))}" if "seed" in report else ""
        parts.append(f"<p>Suite : <code>{esc(str(report['suite']))}</code>{seed}"
                     f" · {len(results)} tâches</p>")
    parts.append("<h2>Synthèse</h2><table><tr><th>Métrique</th>"
                 '<th class="num">Valeur</th></tr>')
    rows = [
        ("Score composite /1000", metrics.get("composite_score_1000", "—")),
        ("Accuracy", f"{metrics.get('accuracy_pct', '—')} %"),
        ("Brier (calibration)", metrics.get("brier_calibration_score", "—")),
        ("Anti-hallucination", f"{metrics.get('anti_hallucination_index_pct', '—')} %"),
        ("Latence moyenne", f"{metrics.get('mean_latency_ms', '—')} ms"),
        ("Tokens consommés", metrics.get("total_tokens_consumed", "—")),
    ]
    if advanced:
        wilson = advanced["accuracy_wilson_95"]
        rows += [
            ("Accuracy IC95 Wilson",
             f"[{_pct(wilson['lower'])} ; {_pct(wilson['upper'])}]"),
            ("ECE (calibration réponse)",
             f"{advanced['ece']:.4f}" if advanced.get('ece') is not None else "n/a (aucune réponse affirmée)"),
            ("AURC (risque-couverture)", f"{advanced['aurc']:.4f}"),
        ]
    parts += [f'<tr><td>{esc(name)}</td><td class="num">{esc(str(value))}</td></tr>'
              for name, value in rows]
    parts.append("</table>")
    if advanced:
        parts.append("<h2>Accuracy par domaine</h2>")
        parts.append(_svg_bars([(domain, bucket["accuracy"])
                                for domain, bucket
                                in advanced["by_domain"].items()]))
        parts.append("<h2>Calibration — taux observé par bin de confiance</h2>")
        parts.append(_svg_bars([
            (f"[{b['lower']:.1f} ; {b['upper']:.1f}) n={b['count']}",
             b["observed_rate"])
            for b in advanced["calibration_bins"] if b["count"]]))
    failures = [r for r in results if not r.get("passed")]
    parts.append(f"<h2>Échecs ({len(failures)}/{len(results)})</h2>")
    if failures:
        parts.append("<table><tr><th>Tâche</th><th>Domaine</th>"
                     '<th class="num">Confiance</th><th>Statut</th>'
                     "<th>Réponse</th></tr>")
        for r in failures:
            parts.append(
                f"<tr><td>{esc(str(r.get('task_id', '?')))} — "
                f"{esc(str(r.get('title', '')))}</td>"
                f"<td>{esc(str(r.get('domain', '')))}</td>"
                f'<td class="num">{float(r.get("declared_confidence", 0)):.2f}</td>'
                f"<td>{esc(str(r.get('epistemic_status', '')))}</td>"
                f"<td>{esc(str(r.get('output_summary', ''))[:80])}</td></tr>")
        parts.append("</table>")
    else:
        parts.append("<p>Aucun échec.</p>")
    if report.get("audit_certificate_sha256"):
        parts.append("<h2>Audit</h2><p>Certificat SHA-256 : "
                     f"<code>{esc(str(report['audit_certificate_sha256']))}</code></p>")
    parts.append("</body></html>")
    return "\n".join(parts) + "\n"


def write_reports(report: dict[str, Any], *, markdown_path: str | Path | None = None,
                  html_path: str | Path | None = None) -> list[Path]:
    """Écrit les rapports demandés (dossiers parents créés) et les retourne."""
    written: list[Path] = []
    for path, content in ((markdown_path, render_markdown(report)
                           if markdown_path else None),
                          (html_path, render_html(report) if html_path else None)):
        if path is None:
            continue
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        written.append(target)
    return written
