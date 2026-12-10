"""Registre de plugins de tâches externes, avec validation stricte.

Trois voies d'extension, toutes validées avant exécution :

1. **Code** : ``registry.register("mon-plugin", factory)`` où ``factory()``
   retourne une :class:`BenchmarkTask` ou une liste de tâches.
2. **Déclaratif** : ``registry.register_specs("mon-plugin", [spec, ...])``
   avec des dicts JSON-sérialisables et un oracle déclaratif
   (``status_is`` / ``answer_equals`` / ``answer_contains``) — aucun code
   arbitraire à faire confiance.
3. **Entry points** : paquets installés déclarant le groupe
   ``sovereign_bench.tasks`` ; les erreurs de chargement sont collectées,
   jamais fatales, et rapportées à l'appelant.

Validation : nom de plugin, unicité des ``task_id`` (dans le plugin et
entre plugins), domaine connu, difficulté 1–5, prompt non vide, payload
dict JSON-sérialisable, évaluateur callable. Un plugin invalide est rejeté
avec :class:`PluginValidationError`, il ne contamine pas la suite.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Callable, Iterable

from .core import BenchmarkTask, EpistemicStatus, SkillDomain

ENTRY_POINT_GROUP = "sovereign_bench.tasks"
_NAME_RE = re.compile(r"^[a-z][a-z0-9_-]{1,63}$")
_SPEC_KEYS = {"task_id", "title", "domain", "difficulty", "prompt", "payload",
              "oracle", "is_adversarial", "expects_unknown_or_conflict"}


class PluginValidationError(ValueError):
    """Plugin ou tâche rejeté par la validation du registre."""


@dataclass(frozen=True)
class PluginInfo:
    name: str
    version: str
    description: str
    source: str  # "code" | "specs" | "entry_point"


def validate_task(task: Any, *, plugin: str = "?") -> BenchmarkTask:
    """Valide une tâche externe ; retourne la tâche ou lève."""
    where = f"plugin « {plugin} »"
    if not isinstance(task, BenchmarkTask):
        raise PluginValidationError(
            f"{where} : tâche de type {type(task).__name__}, "
            "BenchmarkTask attendu")
    if not isinstance(task.task_id, str) or not task.task_id.strip():
        raise PluginValidationError(f"{where} : task_id vide")
    if not isinstance(task.title, str) or not task.title.strip():
        raise PluginValidationError(f"{where} : titre vide ({task.task_id})")
    if not isinstance(task.domain, SkillDomain):
        raise PluginValidationError(
            f"{where} : domaine inconnu {task.domain!r} ({task.task_id})")
    if (not isinstance(task.difficulty, int)
            or isinstance(task.difficulty, bool)
            or not 1 <= task.difficulty <= 5):
        raise PluginValidationError(
            f"{where} : difficulté hors 1–5 ({task.task_id})")
    if not isinstance(task.prompt, str) or not task.prompt.strip():
        raise PluginValidationError(f"{where} : prompt vide ({task.task_id})")
    if not isinstance(task.payload, dict):
        raise PluginValidationError(
            f"{where} : payload non-dict ({task.task_id})")
    try:
        json.dumps(task.payload, ensure_ascii=False)
    except (TypeError, ValueError) as exc:
        raise PluginValidationError(
            f"{where} : payload non JSON-sérialisable ({task.task_id}) : {exc}"
        ) from exc
    if not callable(task.evaluator):
        raise PluginValidationError(
            f"{where} : évaluateur non callable ({task.task_id})")
    return task


def _oracle_evaluator(oracle: Any, *, plugin: str, task_id: str):
    if not isinstance(oracle, dict) or len(oracle) != 1:
        raise PluginValidationError(
            f"plugin « {plugin} » : oracle doit avoir exactement une clé "
            f"({task_id})")
    (kind, expected), = oracle.items()
    if kind == "status_is":
        valid = {s.value for s in EpistemicStatus}
        if expected not in valid:
            raise PluginValidationError(
                f"plugin « {plugin} » : statut oracle inconnu {expected!r} "
                f"({task_id})")
        predicate = lambda out: out.get("status") == expected  # noqa: E731
    elif kind == "answer_equals":
        predicate = lambda out: out.get("answer") == expected  # noqa: E731
    elif kind == "answer_contains":
        if not isinstance(expected, str) or not expected:
            raise PluginValidationError(
                f"plugin « {plugin} » : answer_contains exige une chaîne "
                f"non vide ({task_id})")
        predicate = lambda out: expected in str(out.get("answer", ""))  # noqa: E731
    else:
        raise PluginValidationError(
            f"plugin « {plugin} » : oracle inconnu {kind!r} ({task_id}) ; "
            "attendu status_is, answer_equals ou answer_contains")

    def evaluate(out: dict[str, Any]) -> tuple[bool, float]:
        ok = bool(predicate(out))
        return ok, 1.0 if ok else 0.0
    return evaluate


def task_from_spec(spec: dict[str, Any], *, plugin: str = "?") -> BenchmarkTask:
    """Construit et valide une tâche depuis une spec déclarative."""
    if not isinstance(spec, dict):
        raise PluginValidationError(f"plugin « {plugin} » : spec non-dict")
    unknown = set(spec) - _SPEC_KEYS
    if unknown:
        raise PluginValidationError(
            f"plugin « {plugin} » : clés de spec inconnues {sorted(unknown)}")
    missing = {"task_id", "title", "domain", "prompt", "oracle"} - set(spec)
    if missing:
        raise PluginValidationError(
            f"plugin « {plugin} » : clés de spec manquantes {sorted(missing)}")
    try:
        domain = SkillDomain(str(spec["domain"]))
    except ValueError:
        try:
            domain = SkillDomain[str(spec["domain"]).upper()]
        except KeyError:
            raise PluginValidationError(
                f"plugin « {plugin} » : domaine inconnu {spec['domain']!r}"
            ) from None
    task = BenchmarkTask(
        task_id=spec["task_id"], title=spec["title"], domain=domain,
        difficulty=spec.get("difficulty", 3), prompt=spec["prompt"],
        payload=spec.get("payload", {}),
        evaluator=_oracle_evaluator(spec["oracle"], plugin=plugin,
                                    task_id=str(spec["task_id"])),
        is_adversarial=bool(spec.get("is_adversarial", False)),
        expects_unknown_or_conflict=bool(
            spec.get("expects_unknown_or_conflict", False)))
    return validate_task(task, plugin=plugin)


TaskFactory = Callable[[], "BenchmarkTask | list[BenchmarkTask]"]


class PluginRegistry:
    """Registre validé de fournisseurs de tâches externes."""

    def __init__(self) -> None:
        self._plugins: dict[str, tuple[PluginInfo, TaskFactory]] = {}

    def __len__(self) -> int:
        return len(self._plugins)

    def names(self) -> list[str]:
        return sorted(self._plugins)

    def info(self, name: str) -> PluginInfo:
        return self._plugins[name][0]

    def _check_name(self, name: str, replace: bool) -> None:
        if not isinstance(name, str) or not _NAME_RE.match(name):
            raise PluginValidationError(
                f"nom de plugin invalide {name!r} "
                "(^[a-z][a-z0-9_-]{1,63}$ attendu)")
        if name in self._plugins and not replace:
            raise PluginValidationError(
                f"plugin « {name} » déjà enregistré (replace=True pour écraser)")

    def register(self, name: str, factory: TaskFactory, *,
                 version: str = "0.1.0", description: str = "",
                 replace: bool = False, source: str = "code") -> PluginInfo:
        self._check_name(name, replace)
        if not callable(factory):
            raise PluginValidationError(f"plugin « {name} » : factory non callable")
        info = PluginInfo(name=name, version=str(version),
                          description=str(description), source=source)
        self._plugins[name] = (info, factory)
        return info

    def plugin(self, name: str, **kwargs: Any) -> Callable[[TaskFactory], TaskFactory]:
        """Décorateur : ``@registry.plugin("mon-plugin")``."""
        def decorator(factory: TaskFactory) -> TaskFactory:
            self.register(name, factory, **kwargs)
            return factory
        return decorator

    def register_specs(self, name: str, specs: list[dict[str, Any]], *,
                       version: str = "0.1.0", description: str = "",
                       replace: bool = False) -> PluginInfo:
        # Validation immédiate : une spec cassée échoue à l'enregistrement,
        # pas au milieu d'un benchmark.
        tasks = [task_from_spec(spec, plugin=name) for spec in specs]
        self._check_unique(tasks, plugin=name)
        return self.register(name, lambda: list(tasks), version=version,
                             description=description, replace=replace,
                             source="specs")

    @staticmethod
    def _check_unique(tasks: list[BenchmarkTask], *, plugin: str) -> None:
        seen: set[str] = set()
        for task in tasks:
            if task.task_id in seen:
                raise PluginValidationError(
                    f"plugin « {plugin} » : task_id dupliqué {task.task_id!r}")
            seen.add(task.task_id)

    def build(self, names: Iterable[str] | None = None, *,
              max_tasks: int = 10_000) -> list[BenchmarkTask]:
        """Instancie et valide les tâches des plugins demandés (tous par défaut)."""
        selected = self.names() if names is None else list(names)
        tasks: list[BenchmarkTask] = []
        owner: dict[str, str] = {}
        for name in selected:
            if name not in self._plugins:
                raise PluginValidationError(f"plugin inconnu « {name} »")
            produced = self._plugins[name][1]()
            batch = [produced] if isinstance(produced, BenchmarkTask) else produced
            if not isinstance(batch, (list, tuple)):
                raise PluginValidationError(
                    f"plugin « {name} » : la factory doit retourner une tâche "
                    "ou une liste de tâches")
            for task in batch:
                validate_task(task, plugin=name)
                if task.task_id in owner:
                    raise PluginValidationError(
                        f"task_id {task.task_id!r} fourni par « {owner[task.task_id]} » "
                        f"et « {name} »")
                owner[task.task_id] = name
                tasks.append(task)
                if len(tasks) > max_tasks:
                    raise PluginValidationError(
                        f"suite de plugins trop grande (> {max_tasks} tâches)")
        return tasks

    def load_entry_points(self, *, group: str = ENTRY_POINT_GROUP,
                          entry_points: Iterable[Any] | None = None
                          ) -> tuple[list[str], list[str]]:
        """Charge les plugins installés ; retourne (chargés, erreurs).

        Chaque entry point doit charger une factory callable. Un plugin
        cassé produit une erreur listée, il n'empêche pas les autres.
        """
        if entry_points is None:
            from importlib.metadata import entry_points as discover
            entry_points = discover(group=group)
        loaded: list[str] = []
        errors: list[str] = []
        for entry_point in entry_points:
            name = str(getattr(entry_point, "name", "?"))
            try:
                factory = entry_point.load()
                self.register(name, factory, source="entry_point")
                # Validation à blanc : la factory doit produire des tâches
                # valides dès le chargement, pas pendant le benchmark.
                self.build([name])
                loaded.append(name)
            except Exception as exc:  # plugin tiers : collecter, pas crasher
                self._plugins.pop(name, None)
                errors.append(f"{name} : {type(exc).__name__} : {exc}")
        return loaded, errors
