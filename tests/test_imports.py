"""Check internal dependencies without importing modules or reading user config."""

import ast
from graphlib import TopologicalSorter
from importlib.util import resolve_name
from pathlib import Path


def test_no_cyclic_imports():
    root = Path(__file__).resolve().parents[1]
    modules = {}
    for path in (root / "dita").rglob("*.py"):
        name = ".".join(path.relative_to(root).with_suffix("").parts)
        modules[name.removesuffix(".__init__")] = path
    graph = TopologicalSorter()
    for name, path in modules.items():
        package = name if path.name == "__init__.py" else name.rpartition(".")[0]
        # Include local imports too: delaying an import can hide a cycle at startup.
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                imports = {alias.name for alias in node.names}
            elif isinstance(node, ast.ImportFrom):
                base = resolve_name("." * node.level + (node.module or ""), package)
                imports = {f"{base}.{alias.name}" for alias in node.names}
                if base != package:
                    imports.add(base)
            else:
                continue
            graph.add(name, *imports.intersection(modules))
    graph.prepare()  # raises CycleError with the path through the modules
