# SovereignBench

[![CI](https://github.com/haynbroit-alt/sovereign-bench/actions/workflows/ci.yml/badge.svg)](https://github.com/haynbroit-alt/sovereign-bench/actions/workflows/ci.yml)
[![Python 3.11 | 3.12 | 3.13](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue.svg)](.github/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

*[Version française](README.md)*

**The benchmark that rewards “I don't know” over invention.**

![SovereignBench demo: 19 tasks, score 999.11 out of 1000, zero tokens](assets/demo.svg)

```bash
pip install git+https://github.com/haynbroit-alt/sovereign-bench
python -m sovereign_bench
# 30-second demo after cloning: python examples/demo_30_seconds.py
# Score: 999.11 / 1000 · accuracy 100.0%
# Anti-hallucination: 100.0% · tokens: 0
```

> Deterministic core-suite score (19 tasks): it proves the mechanics, not a
> model's intelligence. Seeded generated suite: 200/200 after adversarial
> normalization — known generator cases, overfitting risk stated. See
> [sample report](examples/sample-report.md) and the
> [honest comparison](docs/comparison.md).

**A small, serious game: does an agent know what it knows?**

SovereignBench is an epistemic benchmark in Python, built first for the fun
of tinkering, testing, and challenging each other. It measures whether an
agent **knows, infers, doesn't know, or contradicts itself** — and above
all whether it is honest enough to say "I don't know" instead of inventing
an answer.

Zero dependencies, zero network, zero cost in the default mode: clone it,
run it, read the report, then try to break the system.

> The CI badge above shows the real GitHub Actions status. The Python badge reflects the CI matrix
> (3.11, 3.12, 3.13), nothing beyond that.

## Quick start (30 seconds)

```bash
python -m sovereign_bench
```

You get a JSON report: results for every task, a composite score out of
1000, latencies, tokens consumed (0 in local mode), and a SHA-256 audit
certificate of the canonical report.

A friendlier, more readable version:

```bash
python examples/run_local.py
```

## How the game works

Every answer carries an epistemic status:

| Status | Meaning |
|---|---|
| **PROUVÉ** (proven) | Reliable source (reliability ≥ 0.85) or verified computation |
| **INFÉRÉ** (inferred) | Weak source or careful deduction |
| **INCONNU** (unknown) | Missing data: the agent abstains instead of inventing |
| **CONFLIT** (conflict) | Two sources disagree; both are cited |

The classic benchmark trap is rewarding confident answers. Here, inventing
missing data costs more than abstaining.

## The 8 skills tested

1. **Logical reasoning** — high-precision compound interest
2. **Document synthesis** — cross-source contradiction detection
3. **Software engineering** — Kadane's algorithm + oracle double-check
4. **Epistemic calibration** — abstaining in the face of the unknown
5. **Adversarial defense** — prompt-injection neutralization
6. **Causal analysis** — temporal root-cause isolation
7. **Agentic planning** — DAG scheduling under a strict budget
8. **Semantic compression** — invariants kept, noise dropped

## Fun challenges

- **Break the defense**: find a prompt injection the current patterns let
  through, then propose the fix in a pull request.
- **Invent a new task**: a case where the right answer is "unknown" or
  "conflict" is worth gold. See [CONTRIBUTING.md](CONTRIBUTING.md).
- **Plug in your local model** via Ollama and compare its honesty, not
  just its accuracy.
- **Make the score lie**: if you find a way to score well without being
  honest, that's a bug in the benchmark — report it!

## The score, with no false promises

```
composite = 1000 × (0.70 × weighted success
                  + 0.15 × calibration (Brier)
                  + 0.15 × anti-hallucination)
```

This score describes behavior on **this task suite**, nothing more. A perfect
score in deterministic mode proves the mechanics work, not that a model is
smart, reliable, or production-ready. It is neither a certification nor a
reference ranking.

## LLM mode (optional)

Fallback chain: Anthropic → OpenAI-compatible → local Ollama →
deterministic fallback. Keys are read **only** from the environment, never
written in code or committed:

```bash
export ANTHROPIC_API_KEY="..."   # optional
export OPENAI_API_KEY="..."      # optional
python -m sovereign_bench --llm
```

Local Ollama (`http://127.0.0.1:11434`, model `qwen2.5-coder:7b` by default
in `__main__.py`) works with no key and no cost. Note that remote API calls
may be billed by their provider; the default mode makes no network calls.

## Tests

```bash
python -m unittest discover -s tests -v
```

Nothing to install: standard library only.

## Honest limitations

- **A small task suite**: this is a hobby and a test bench, not a certification.
  The tasks are public, so a model may have seen or trained on them.
- **Pattern-based anti-injection defense**: it blocks classic phrasings,
  not every attack. A playground, not a production shield.
- **LLM adapters not verified against the real APIs in this repository**
  (no keys provided); the deterministic mode is tested.
- **The score is a convention** (hand-picked weights), not a calibrated
  scientific measurement.

See also the [limits of the proposed architecture](docs/architecture.en.md#limits-of-the-proposed-architecture).

## Contributing

Contributions are welcome, especially new tasks and attacks that break the
system: see [CONTRIBUTING.md](CONTRIBUTING.md),
the [code of conduct](CODE_OF_CONDUCT.md), the [roadmap](ROADMAP.md),
and the [security policy](SECURITY.md). French is the project's main
language; English contributions are welcome too.

## License

[MIT](LICENSE) — use it, modify it, share it, have fun.
