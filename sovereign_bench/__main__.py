"""Point d'entrée : python -m sovereign_bench [--llm] [--suite generated]

Sans --llm : benchmark 100 % déterministe local, aucun appel réseau, 0 €.
Avec --llm : chaîne Anthropic -> OpenAI-compatible -> Ollama, repli local.
Les clés viennent de l'environnement, jamais du code.

Exemples :
    python -m sovereign_bench
    python -m sovereign_bench --suite generated --seed 42 --count 200 \
        --report-md rapport.md --report-html rapport.html
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys

from .core import (LLMConfig, ProviderType, ResilientMultiProviderRouter,
                   SovereignBenchCore, seed_demo_knowledge)
from .generators import evaluate_tasks, generate_suite, seed_generated_knowledge
from .metrics import summarize_results
from .report import write_reports


async def _run(use_llm: bool, suite: str, seed: int, count: int) -> dict:
    router = None
    if use_llm:
        router = ResilientMultiProviderRouter(
            configs=[
                LLMConfig(ProviderType.ANTHROPIC, "claude-sonnet-4-6"),
                LLMConfig(ProviderType.OPENAI_COMPATIBLE, "gpt-4o"),
                LLMConfig(ProviderType.OLLAMA, "qwen2.5-coder:7b"),
            ],
            allow_deterministic_fallback=True,
        )
    core = SovereignBenchCore("SovereignBench-MultiProvider-2026",
                              llm_router=router, prefer_llm=use_llm)
    if suite == "generated":
        generated = generate_suite(seed=seed, count=count)
        seed_generated_knowledge(core, generated)
        report = await evaluate_tasks(core, generated.tasks)
        report["suite"] = "generated"
        report["seed"] = seed
        report["family_counts"] = generated.family_counts()
        report["suite_fingerprint_sha256"] = generated.fingerprint()
        return report
    seed_demo_knowledge(core)
    report = await core.run_ultimate_benchmark()
    report["suite"] = "core"
    report["seed"] = seed
    report["advanced_metrics"] = summarize_results(report["results"], seed=seed)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="SovereignBench")
    parser.add_argument("--llm", action="store_true",
                        help="Utiliser les fournisseurs LLM (clés en environnement)")
    parser.add_argument("--suite", choices=("core", "generated"), default="core",
                        help="Suite à exécuter (défaut : core, 19 tâches)")
    parser.add_argument("--seed", type=int, default=42,
                        help="Graine déterministe (suite générée, bootstrap)")
    parser.add_argument("--count", type=int, default=200,
                        help="Nombre de tâches de la suite générée (défaut : 200)")
    parser.add_argument("--report-md", metavar="CHEMIN",
                        help="Écrire aussi le rapport Markdown à ce chemin")
    parser.add_argument("--report-html", metavar="CHEMIN",
                        help="Écrire aussi le rapport HTML autonome à ce chemin")
    args = parser.parse_args()
    if args.count < 1:
        parser.error("--count doit être >= 1")
    report = asyncio.run(_run(args.llm, args.suite, args.seed, args.count))
    if args.report_md or args.report_html:
        write_reports(report, markdown_path=args.report_md,
                      html_path=args.report_html)
    payload = json.dumps(report, indent=2, ensure_ascii=False)
    if sys.stdout.encoding:
        try:
            payload.encode(sys.stdout.encoding)
        except UnicodeEncodeError:
            # Les échappements JSON préservent le texte dans un flux limité.
            payload = json.dumps(report, indent=2)
    print(payload)


if __name__ == "__main__":
    main()
