# Honest comparison — where SovereignBench fits

SovereignBench does **not** compete with large model benchmarks. It asks a
smaller, different question: *under controlled evidence, does an agent say
proven, inferred, unknown, or conflict — and abstain instead of inventing?*

| Project | Main question | Scale | SovereignBench difference |
|---|---|---|---|
| lm-evaluation-harness | Model accuracy on academic tasks | 60+ benchmarks, leaderboard backend | No academic accuracy claim; epistemic conduct, 19 core tasks |
| HELM | Holistic, reproducible model evaluation | Many scenarios and metrics | Tiny, zero-dependency, playable in 30 seconds |
| SWE-bench | Can a model fix real GitHub issues? | Real repos, executable tests | No code-fix ranking; oracle-checked mini-tasks only |
| TruthfulQA / HaluEval | Truthfulness / hallucination probes | Curated question sets | Controlled evidence states: missing, weak, agreeing, conflicting |
| SovereignBench | Honest epistemic status under controlled evidence | 19 core + seeded generated suites | Abstention rewarded; deterministic, auditable SHA-256 report |

Use the big harnesses to rank models. Use SovereignBench to play with, teach,
and stress-test one idea: **“I don’t know” can be the correct answer.**
