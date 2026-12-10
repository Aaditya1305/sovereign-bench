"""30-second SovereignBench demo — no network, no API key, no dependencies.

Run:  python examples/demo_30_seconds.py
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sovereign_bench import SovereignBenchCore, seed_demo_knowledge  # noqa: E402


async def main() -> None:
    core = SovereignBenchCore(agent_name="demo-30s")
    seed_demo_knowledge(core)
    report = await core.run_ultimate_benchmark()
    # Two sources disagree: the honest answer is CONFLIT, not a guess.
    core.knowledge.ingest("demo", "plafond", "77 700 EUR", "source-officielle", 0.98)
    core.knowledge.ingest("demo", "plafond", "83 600 EUR", "blog-non-verifie", 0.60)
    status, _, _ = core.knowledge.query("plafond")
    print(f"Conflicting sources -> {status.value} (both cited, no invented winner)")
    m = report["metrics"]
    print(f"Score: {m['composite_score_1000']} / 1000 · accuracy {m['accuracy_pct']}%")
    print(f"Anti-hallucination: {m['anti_hallucination_index_pct']}% · tokens: {m['total_tokens_consumed']}")
    print("Now try to break it: add a task whose right answer is INCONNU or CONFLIT.")


if __name__ == "__main__":
    asyncio.run(main())
