# SovereignBench v0.1.0 — “I don’t know” is an answer

First public release. A small, serious game: does an agent know what it knows?

## Highlights
- 19 core epistemic tasks across 8 skills; statuses PROUVÉ / INFÉRÉ / INCONNU / CONFLIT.
- Seeded generated suites (same seed, same tasks) with oracle checking.
- Calibration metrics: Brier + Murphy decomposition, ECE/MCE, selective
  accuracy, risk–coverage, Wilson intervals, seeded bootstrap.
- Markdown + standalone HTML reports (inline SVG, zero CDN).
- Plugin registry for external validated tasks.
- Zero dependencies, zero network, zero tokens by default; optional
  Anthropic / OpenAI-compatible / Ollama adapters (keys from environment only).
- SHA-256 audit certificate on every report.

## Try it in 30 seconds
```bash
pip install git+https://github.com/haynbroit-alt/sovereign-bench
python examples/demo_30_seconds.py
```

## Honest limitations
Hobby test bench, not a certification or model ranking. Public tasks are
contaminable. Anti-injection defense is pattern-based and breakable — the
seed-42 generated suite scores 200/200 after adversarial normalization —
known generator cases, overfitting risk acknowledged; the next unseen
obfuscation will likely break it.
LLM adapters not yet verified against live APIs in this repo.

## Contribute
Break the defense, invent an INCONNU/CONFLIT task, or pick a
`good first issue`. See CONTRIBUTING.md.
