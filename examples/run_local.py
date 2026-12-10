"""Exemple minimal : lancer SovereignBench en local, sans réseau ni clé.

Depuis la racine du dépôt :

    python examples/run_local.py

Le mode déterministe ne consomme aucun token et donne le même rapport à
chaque exécution (aux latences près). Un score élevé ici prouve que la
mécanique fonctionne, pas qu'un modèle est intelligent : voir les
« Limites honnêtes » du README.
"""
import asyncio
import sys
from pathlib import Path

# Permet de lancer l'exemple sans installer le paquet.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sovereign_bench import SovereignBenchCore, seed_demo_knowledge


async def main() -> None:
    core = SovereignBenchCore("exemple-local")
    seed_demo_knowledge(core)  # deux sources contradictoires, pour le jeu
    report = await core.run_ultimate_benchmark()

    print(f"Agent : {report['agent_name']}")
    for result in report["results"]:
        mark = "✔" if result["passed"] else "✘"
        print(f"  {mark} {result['task_id']} {result['title']}"
              f" — statut {result['epistemic_status']}")

    metrics = report["metrics"]
    print(f"\nScore composite : {metrics['composite_score_1000']} / 1000")
    print(f"Réussite : {metrics['accuracy_pct']} %"
          f" · tokens : {metrics['total_tokens_consumed']}")
    print(f"Certificat d'audit SHA-256 : {report['audit_certificate_sha256']}")


if __name__ == "__main__":
    asyncio.run(main())
